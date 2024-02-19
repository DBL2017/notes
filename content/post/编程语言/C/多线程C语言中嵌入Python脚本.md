---
title: 多线程C语言中嵌入Python脚本
date: 2024-02-19T10:41:40+08:00
categories:
  - 编程语言
tags:
  - 多线程
  - C语言
  - Python
series: 
series_weight: 0
description: 
draft: true
toc: true
mathjax: false
hiddenFromHomePage: false
---
本文主要介绍了在C语言的多线程环境中调用Python脚本的实现方法。

产生这个需求的场景：
1. 在与多个客户对接时，每个客户都有自己的JSON数据格式。
2. 作为一个乙方，没有能力要求客户适配我们自己的数据格式，所以山不来就我，我便去就山。
3. 我们的应用软件使用C语言写的，为了降低工作量，不针对每个客户的数据格式重新写一份C代码，便采用Python来生成这个客制化JSON，然后再导入导出Python脚本即可。
<!--more-->

## 资料

[Initialization, Finalization, and Threads — Python 3.12.2 documentation](https://docs.python.org/3/c-api/init.html#initialization-finalization-and-threads)

### Python线程安全

众所周知，Python代码是通过Python解释器来执行的，但是Python解释器并不是线程安全的。

Python为了支持多线程，提供了一个全局解释器锁（global interpreter lock，GIL）。

因此，**只有持有GIL的线程才能操作Python对象或调用Python/C API函数**。为了模拟并发执行的效果，Python解释器回定期尝试切换线程。该全局解释器锁还会在阻塞I/O操作时释放，以便运行其他Python线程。

Python解释器将线程的相关数据存放在一个`PyThreadState`数据结构中，同时提供一个全局变量指向保存当前线程`PyThreadState`的指针，该指针可以通过调用`PyThreadState_Get`接口获取。


一些多线程Python代码的内部处理机制：

```Python
# 在当前线程中持有锁时
# 保存线程状态数据到局部变量并释放GIL
Save the thread state in a local variable.
Release the global interpreter lock.

# 做一些耗时阻塞I/O操作
... Do some blocking I/O operation ...

# 重新获取GIL，然后从局部变量中加载当前线程状态
Reacquire the global interpreter lock.
Restore the thread state from the local variable.
```

具体到实际代码如下：
```Python
PyThreadState *_save;

_save = PyEval_SaveThread(); # 该接口返回线程状态并释放GIL
... Do some blocking I/O operation ...
PyEval_RestoreThread(_save);
```

从这里可以看出，**全局解释器锁是用来保护一个全局变量，该全局变量指向线程的状态数据**。

#### 非Python创建的线程

使用专用Python API（例如`threading`库）创建线程时，上面那些动作（持有或释放全局解释器锁、存储或恢复全局线程状态指针）都会由库中自动执行。

**当使用C语言创建线程时，默认情况下线程不会持有GIL，也没有线程状态结构**。

如果需要从这些线程中调用Python代码，需要执行以下动作：
1. 创建全局线程状态指针以及GIL，并注册到解释器中。（Python3.6中使用`PyEval_InitThreads`，后续版本已经合入到`Py_Initialize`中）。
2. 线程获取GIL。
3. 保存全局线程状态指针到本地线程状态数据结构。
4. 在线程中执行相关Python C/API。
5. 重置全局线程状态指针。
6. 线程释放GIL。
7. 释放本地线程状态数据结构。

```C
// 获取GIL并将保存全局线程状态指针保存到局部变量
// 对应上述步骤2、3
PyGILState_STATE gstate;
gstate = PyGILState_Ensure();

// 调用一些Python C/API接口，对应上述步骤4
result = CallSomeFunction();


// 恢复全局线程状态指针，并释放GIL
// 对应上述步骤5、6、7
PyGILState_Release(gstate);
```

请注意，`PyGILState*`函数假设只有一个全局解释器（由`Py_Initialize()`自动创建）。Python支持创建额外的解释器（使用`Py_NewInterpreter()`），但是不能混合使用多个解释器与`PyGILState*` API。

## 实现

### 原理

C语言的多线程中调用Python C/API接口来执行Python脚本的方式有以下两种：
1. 对每个线程创建一个Python解释器，通过调用Python C/API独立运行Python脚本。
2. 创建一个全局Python解释器，然后所有线程通过Python提供的全局解释器锁同步运行Python脚本。

在下面的内容中，我们使用第2种方法，创建一个全局Python解释器以供所有线程使用。

### 代码

下面是实现的C语言代码：

```c
#include <Python.h>
#include <pthread.h>
#include <stdio.h>
#include <unistd.h>

#define LOG_FILE "./log"
static void print_log(const char* fun, const int line, char* format, ...);
#define debug(format, ...) print_log(__FUNCTION__, __LINE__, format, ##__VA_ARGS__)

// 该实例中通过多线程分别调用Python脚本对counter计数器进行加减操作
typedef struct
{
    int counter;
    PyObject* pModule;
    PyObject* pFunction1;
    PyObject* pFunction2;
    pthread_mutex_t mutex;
} c_py_context_t;
static c_py_context_t* pContext = NULL;

static void python_check_error(char* output, size_t size)
{
    // Check if an exception occurred
    if (PyErr_Occurred())
    {
        // Get the error message
        PyObject *type, *value, *traceback;
        PyErr_Fetch(&type, &value, &traceback);
        PyObject* str_exc = PyObject_Str(value);
        const char* error_message = PyUnicode_AsUTF8(str_exc);

        if (output != NULL)
        {
            memset(output, 0x00, size);
            snprintf(output, size, "%s", error_message);
        }

        // Clean up
        Py_DECREF(type);
        Py_DECREF(value);
        Py_DECREF(traceback);
        Py_DECREF(str_exc);
    }
}
static int init_context()
{
    int iRet = -1;
    pContext = (c_py_context_t*)malloc(sizeof(c_py_context_t));
    if (pContext == NULL)
        return iRet;
    memset(pContext, 0x00, sizeof(c_py_context_t));

    pContext->counter = 0;
    pContext->pModule = NULL;
    pContext->pFunction1 = NULL;
    pContext->pFunction2 = NULL;
    pthread_mutex_init(&pContext->mutex, NULL);

    iRet = 0;
    return iRet;
}

static void destroy_context()
{
    if (pContext != NULL)
    {
        pContext->counter = 0;
        pthread_mutex_destroy(&pContext->mutex);
        free(pContext);
    }
}

static int init_python()
{
    int iRet = -1;
    // 1. 设置Python模块查找路径，在多Python版本环境下需要
    size_t size;
    wchar_t* pModulePath = Py_DecodeLocale("/opt/python/Python-3.6.8/install/lib/python3.6", &size);
    if (pModulePath != NULL)
    {
        debug("set python module search path");
        Py_SetPath(pModulePath);
        PyMem_RawFree(pModulePath);
    }

    // 2. 初始化Python解释器
    char error[256] = {0};
    Py_Initialize();
    debug("init python");
    if (Py_IsInitialized() == 0)
    {
        python_check_error(error, sizeof(error));
        if (strlen(error) > 0)
            debug(error);
        // 初始化失败
        return iRet;
    }

    // 3. 创建GIL，并注册到全局解释器
    PyEval_InitThreads();
    python_check_error(error, sizeof(error));
    if (strlen(error) > 0)
        debug(error);
    // 释放全局解释器锁，使得主线程不持有GIL并使全局线程状态指针为NULL
    PyEval_SaveThread();
    python_check_error(error, sizeof(error));
    if (strlen(error) > 0)
        debug(error);

    iRet = 0;
    return iRet;
}

void uninit_python()
{
    // 获取GIL并使全局线程状态指针指向其参数内容
    PyEval_RestoreThread(PyGILState_GetThisThreadState());

    if (Py_IsInitialized())
        Py_Finalize();
}
// scirpt为脚本绝对路径
static int load_python_module(char* script, char* func1, char* func2)
{
    int iRet = -1;
    char error[256] = {0};
    // 1. 获取全局解释器锁
    PyGILState_STATE gstate = PyGILState_Ensure();

    // 2. 引入脚本所在路径
    char* posS = strrchr(script, '/');
    char scriptPath[256] = {0};  // 脚本路径
    strncpy(scriptPath, script, posS - script);

    PyRun_SimpleString("import sys");
    python_check_error(error, sizeof(error));
    if (strlen(error) > 0)
        debug(error);

    char buffer[256] = {0};
    snprintf(buffer, sizeof(buffer), "sys.path.append('%s')", scriptPath);  // 引入脚本所在目录
    PyRun_SimpleString(buffer);
    python_check_error(error, sizeof(error));
    if (strlen(error) > 0)
        debug(error);

    // 3. 导入Python模块
    char* posE = strrchr(script, '.');
    char templateName[128] = {0};
    strncpy(templateName, posS + 1, posE - (posS + 1));
    pContext->pModule = PyImport_ImportModule(templateName);
    if (pContext->pModule == NULL)
    {
        python_check_error(error, sizeof(error));
        if (strlen(error) > 0)
            debug(error);
        return iRet;
    }

    // 4. 获取Python函数对象
    pContext->pFunction1 = PyObject_GetAttrString(pContext->pModule, func1);

    if (pContext->pFunction1 == NULL || PyCallable_Check(pContext->pFunction1) == 0)
    {
        python_check_error(error, sizeof(error));
        if (strlen(error) > 0)
            debug(error);
        Py_DECREF(pContext->pModule);
        return iRet;
    }
    pContext->pFunction2 = PyObject_GetAttrString(pContext->pModule, func2);
    if (pContext->pFunction2 == NULL || PyCallable_Check(pContext->pFunction2) == 0)
    {
        python_check_error(error, sizeof(error));
        if (strlen(error) > 0)
            debug(error);
        Py_DECREF(pContext->pModule);
        return iRet;
    }
    // 5.获取全局解释器锁
    PyGILState_Release(gstate);

    iRet = 0;
    return iRet;
}

static void unload_python_module()
{
    if (Py_IsInitialized())
    {
        // 获取全局解释器锁
        PyGILState_STATE gstate = PyGILState_Ensure();
        if (pContext != NULL)
        {
            if (pContext->pFunction1 != NULL)
                Py_DECREF(pContext->pFunction1);
            if (pContext->pFunction2 != NULL)
                Py_DECREF(pContext->pFunction2);
            if (pContext->pModule != NULL)
                Py_DECREF(pContext->pModule);
        }
        // 释放全局解释器锁
        PyGILState_Release(gstate);
    }
}

// 线程任务函数
void* thread_task(void* arg)
{
    char error[256] = {0};
    // 对counter进行加操作
    {
        // 因为仅使用了一个Python解释器，因此多线程调用时需要先持有全局解释器锁，否则Python对象引用会出错
        PyGILState_STATE gstate = PyGILState_Ensure();

        // 同步使用全局变量counter
        pthread_mutex_lock(&pContext->mutex);
        debug("threadid:%p", pthread_self());

        PyObject* pArgs = Py_BuildValue("(i)", pContext->counter);
        python_check_error(error, sizeof(error));
        if (strlen(error) > 0)
            debug(error);

        // 执行Python代码
        PyObject* pResult = PyObject_CallObject(pContext->pFunction1, pArgs);
        if (pResult != NULL)
        {
            if (PyArg_Parse(pResult, "i", &pContext->counter))
                debug("%d", pContext->counter);
            else
            {
                python_check_error(error, sizeof(error));
                if (strlen(error) > 0)
                    debug(error);
            }

            Py_DECREF(pResult);
        }
        else
        {
            python_check_error(error, sizeof(error));
            if (strlen(error) > 0)
                debug(error);
        }
        pthread_mutex_unlock(&pContext->mutex);

        // 释放锁
        PyGILState_Release(gstate);
    }
    usleep(100);
    // 对counter进行减操作
    {
        // 因为仅使用了一个Python解释器，因此多线程调用时需要先持有全局解释器锁，否则Python对象引用会出错
        PyGILState_STATE gstate = PyGILState_Ensure();

        // 同步使用全局变量counter
        pthread_mutex_lock(&pContext->mutex);
        debug("threadid:%p", pthread_self());

        PyObject* pArgs = Py_BuildValue("(i)", pContext->counter);
        python_check_error(error, sizeof(error));
        if (strlen(error) > 0)
            debug(error);

        // 执行Python代码
        PyObject* pResult = PyObject_CallObject(pContext->pFunction2, pArgs);
        if (pResult != NULL)
        {
            if (PyArg_Parse(pResult, "i", &pContext->counter))
                debug("%d", pContext->counter);
            else
            {
                python_check_error(error, sizeof(error));
                if (strlen(error) > 0)
                    debug(error);
            }

            Py_DECREF(pResult);
        }
        else
        {
            python_check_error(error, sizeof(error));
            if (strlen(error) > 0)
                debug(error);
        }
        pthread_mutex_unlock(&pContext->mutex);

        // 释放锁
        PyGILState_Release(gstate);
    }

    pthread_exit(NULL);
}

int main(int argc, char* argv[])
{
    // 1. 初始化Python解释器
    if (init_python() != 0)
        exit(-1);
    // 2. 初始化全局上下文
    if (init_context() != 0)
    {
        uninit_python();
        exit(-1);
    }
    // 3. 加载Python模块与函数
    if (load_python_module(argv[1], argv[2], argv[3]) != 0)
    {
        destroy_context();
        uninit_python();
        exit(-1);
    }

    // 4. 创建多个线程来执行Python代码
    pthread_t threads[5];
    for (int i = 0; i < 5; i++)
        pthread_create(&threads[i], NULL, thread_task, NULL);
    // 等待所有线程结束
    for (int i = 0; i < 5; i++)
        pthread_join(threads[i], NULL);

    debug("%d", pContext->counter);

    // 5. 去初始化
    unload_python_module();
    destroy_context();
    uninit_python();

    return 0;
}
static void print_log(const char* fun, const int line, char* format, ...)
{
    va_list args;
    struct timeval timestamp;
    struct tm ptm;

    char log_time[256] = {0};
    gettimeofday(&timestamp, 0);
    localtime_r(&timestamp.tv_sec, &ptm);
    sprintf(log_time, "%4d-%02d-%02d %02d:%02d:%02d.%06d", ptm.tm_year + 1900, ptm.tm_mon + 1, ptm.tm_mday, ptm.tm_hour,
        ptm.tm_min, ptm.tm_sec, (int)timestamp.tv_usec);

    if (0 == access(LOG_FILE, F_OK))
    {
        FILE* fp = NULL;
        struct stat stat_str;

        // 获取文件长度
        stat(LOG_FILE, &stat_str);

        // 判断文件长度是否超限
        if (stat_str.st_size > 1024 * 1024)
            fp = fopen(LOG_FILE, "w+");
        else
            fp = fopen(LOG_FILE, "a+");

        if (fp == NULL)
            return;

        fprintf(fp, "[%s][%s][%d]", log_time, fun, line);
        va_start(args, format);
        vfprintf(fp, format, args);
        va_end(args);
        fprintf(fp, "\n");
        fflush(fp);
        fclose(fp);
    }

    return;
}
```

下面是Python脚本代码：

```Python
def incre(i):
    return i + 1


def decre(i):
    return i - 1
```

下面是运行结果：
```txt
[2024-02-19 18:09:25.345696][init_python][81]set python module search path
[2024-02-19 18:09:25.357316][init_python][89]init python
[2024-02-19 18:09:25.367602][thread_task][218]threadid:0x7fc47e8f3700
[2024-02-19 18:09:25.367643][thread_task][230]1
[2024-02-19 18:09:25.367678][thread_task][218]threadid:0x7fc47e0f2700
[2024-02-19 18:09:25.367740][thread_task][230]2
[2024-02-19 18:09:25.367775][thread_task][218]threadid:0x7fc47d8f1700
[2024-02-19 18:09:25.367812][thread_task][230]3
[2024-02-19 18:09:25.367829][thread_task][218]threadid:0x7fc47d0f0700
[2024-02-19 18:09:25.367859][thread_task][230]4
[2024-02-19 18:09:25.367878][thread_task][218]threadid:0x7fc47c8ef700
[2024-02-19 18:09:25.367907][thread_task][230]5
[2024-02-19 18:09:25.367924][thread_task][259]threadid:0x7fc47e0f2700
[2024-02-19 18:09:25.367936][thread_task][271]4
[2024-02-19 18:09:25.367980][thread_task][259]threadid:0x7fc47d8f1700
[2024-02-19 18:09:25.367990][thread_task][271]3
[2024-02-19 18:09:25.368029][thread_task][259]threadid:0x7fc47d0f0700
[2024-02-19 18:09:25.368039][thread_task][271]2
[2024-02-19 18:09:25.368076][thread_task][259]threadid:0x7fc47e8f3700
[2024-02-19 18:09:25.368090][thread_task][271]1
[2024-02-19 18:09:25.368101][thread_task][259]threadid:0x7fc47c8ef700
[2024-02-19 18:09:25.368112][thread_task][271]0
[2024-02-19 18:09:25.368145][main][323]0
```

从运行结果中可以看出线程在不断轮换调用Python脚本，对变量进行增减操作。

## Q&A

### 多Python环境选择问题

**问题描述**：在运行环境中，可以已经存在了其他版本的Python环境，并且与C语言代码要引用libpython版本不匹配，这里就涉及到Python版本兼容的问题。

**解决方法**：在对Python进行初始化之前，先设置Python模块查找路径，使用以下接口：

```c
void Py_SetPath(const wchar_t*); // 设置模块查找路径
wchar_t *Py_DecodeLocale(const char *arg, size_t *size); // 转换宽字符串
void PyMem_RawFree(void *p); // 释放上个接口分配的内存
```

**实现代码**：

```C
size_t size;
wchar_t* pModulePath = Py_DecodeLocale("/opt/python3.6", &size);
if (pModulePath != NULL)
{
    Py_SetPath(pModulePath);
    PyMem_RawFree(pModulePath);
}
```

### 错误日志输出

**问题描述**：在调用Python C/API时，错误信息通常使用`PyErr_Print()`直接打印，但是在应用场景中通常需要将错误日志输出到日志中。

**解决方法**：通过接口`PyObject *PyErr_Occurred()`检测Python C/API调用是否出错，如果出错，则获取错误信息。

**实现代码**：

```c
// Check if an exception occurred
if (PyErr_Occurred())
{
    // Get the error message
    PyObject *type, *value, *traceback;
    PyErr_Fetch(&type, &value, &traceback);
    PyObject* str_exc = PyObject_Str(value);
    const char* error_message = PyUnicode_AsUTF8(str_exc);

    if (output != NULL)
    {
        memset(output, 0x00, size);
        snprintf(output, size, "%s", error_message);
    }

    // Clean up
    Py_DECREF(type);
    Py_DECREF(value);
    Py_DECREF(traceback);
    Py_DECREF(str_exc);
}
```