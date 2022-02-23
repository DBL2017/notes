---
title: "Mermaid使用方式"
date: 2022-02-23T17:57:18+08:00
categories: [Mermaid]
tags: [Mermaid]
description:
draft: false
toc: false
---

`Mermaid`是基于`Javascript`的一个图标可视化工具，可以使您基于代码创建图表。

`Mermaid`的一个在线编辑站，[在线编辑Mermaid](https://mermaid-js.github.io/mermaid-live-editor)。
<!--more-->

~~~txt
graph TD
    A(面试)-->B(笔试)
    A-->C(面试)
    C-->C1(数据结构与算法*)
    C-->C2(计算机网络)
    C-->C3(操作系统Linux)
    B-->B1(数据结构与算法*)
~~~

{{<mermaid>}}
graph TD
    A(面试)-->B(笔试)
    A-->C(面试)
    C-->C1(数据结构与算法*)
    C-->C2(计算机网络)
    C-->C3(操作系统Linux)
    B-->B1(数据结构与算法*)
{{</mermaid>}}

~~~txt
graph LR
    A(Christmas) -->|Get money| B(Go shopping)
    B --> C{Let me think}
    C -->|One| D[Laptop]
    C -->|Two| E[iPhone]
    C -->|Three| F[fa:fa-car Car]
~~~

{{<mermaid>}}
graph LR
    A(Christmas) -->|Get money| B(Go shopping)
    B --> C{Let me think}
    C -->|One| D[Laptop]
    C -->|Two| E[iPhone]
    C -->|Three| F[fa:fa-car Car]
{{</mermaid>}}

~~~txt
sequenceDiagram
    Alice->>+John: Hello John, how are you?
    Alice->>+John: John, can you hear me?
    John-->>-Alice: Hi Alice, I can hear you!
    John-->>-Alice: I feel great!
~~~

{{<mermaid>}}
sequenceDiagram
    Alice->>+John: Hello John, how are you?
    Alice->>+John: John, can you hear me?
    John-->>-Alice: Hi Alice, I can hear you!
    John-->>-Alice: I feel great!
{{</mermaid>}}

~~~txt
classDiagram
    Animal <|-- Duck
    Animal <|-- Fish
    Animal <|-- Zebra
    Animal : +int age
    Animal : +String gender
    Animal: +isMammal()
    Animal: +mate()
    class Duck{
      +String beakColor
      +swim()
      +quack()
    }
    class Fish{
      -int sizeInFeet
      -canEat()
    }
    class Zebra{
      +bool is_wild
      +run()
    }
~~~

{{<mermaid>}}
classDiagram
    Animal <|-- Duck
    Animal <|-- Fish
    Animal <|-- Zebra
    Animal : +int age
    Animal : +String gender
    Animal: +isMammal()
    Animal: +mate()
    class Duck{
      +String beakColor
      +swim()
      +quack()
    }
    class Fish{
      -int sizeInFeet
      -canEat()
    }
    class Zebra{
      +bool is_wild
      +run()
    }
{{</mermaid>}}

~~~txt
pie title Pets adopted by volunteers
    "Dogs" : 386
    "Cats" : 85
    "Rats" : 15
~~~

{{<mermaid>}}
pie title Pets adopted by volunteers
    "Dogs" : 386
    "Cats" : 85
    "Rats" : 15
{{</mermaid>}}
