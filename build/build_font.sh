#!/bin/bash

python build/generate_font_text.py \
	--input-dir public \
	--output font_text.txt
pyftsubset themes/maupassant/static/fonts/HYShuFang_65W.woff2 \
	--output-file=themes/maupassant/static/fonts/HYShuFang_65W.subset.woff2 \
	--flavor=woff2 \
	--text-file=font_text.txt \
	--layout-features="*" \
	--notdef-glyph \
	--notdef-outline \
	--recommended-glyphs
python build/generate_font_text.py \
	--input-dir public \
	--output font_text.txt
pyftsubset themes/maupassant/static/fonts/FiraCodeRegularNerdFontComplete.woff2 \
	--output-file=themes/maupassant/static/fonts/FiraCodeRegularNerdFontComplete.subset.woff2 \
	--flavor=woff2 \
	--text-file=font_text.txt \
	--layout-features="*" \
	--notdef-glyph \
	--notdef-outline \
	--recommended-glyphs
python build/generate_font_text.py \
	--input-dir public \
	--output font_text.txt
pyftsubset themes/maupassant/static/fonts/JetBrainsMono-Regular.woff2 \
	--output-file=themes/maupassant/static/fonts/JetBrainsMono-Regular.subset.woff2 \
	--flavor=woff2 \
	--text-file=font_text.txt \
	--layout-features="*" \
	--notdef-glyph \
	--notdef-outline \
	--recommended-glyphs
