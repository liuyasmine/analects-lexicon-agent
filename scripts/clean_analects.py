#!/usr/bin/env python3
"""Reassemble the checked Gutenberg 4094 bilingual Analects TXT (Python 3.10+).

Usage from the project directory: python3 scripts/clean_analects.py
Defaults: data/raw/pg4094.txt -> data/processed, relative to project location.
Optional --input and --out arguments can override these defaults.
No third-party packages. Original input is never edited. No machine translation.
Output: analects_aligned.txt, parallel_passages.jsonl, cleaning_report.json.
Chapter IDs follow this Legge edition; they may differ from other editions.
Structural alignment is not certification of wording or translation accuracy.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

SOURCE_SHA256 = 'e92780d776ce096aac09e8416a70e1d421d3074de9e35c852c0565b456e42d30'
EXPECTED = [16,24,26,26,27,28,37,21,30,18,25,24,30,47,41,14,26,11,25,3]
TITLES = ['學而','為政','八佾','里仁','公冶長','雍也','述而','泰伯','子罕','鄉黨',
          '先進','顏淵','子路','憲問','衛靈公','季氏','陽貨','微子','子張','堯曰']
CN_CHAPTER = r'【第?([一二三四五六七八九十廿卅]+)章】'
EN_CHAPTER = r'\bCHAP(?:TER)?\.?\s+([IVXLC]+)(?:\.|(?=\s))'
BOUNDARIES = {
    3: ('【一節】王孫賈問曰','【十三章】【一節】王孫賈問曰'),
    4: ('【第八章】子曰、士志於道','【第九章】子曰、士志於道'),
    5: ('顏淵季路侍。','【廿五章】顏淵季路侍。'),
    7: ('子曰、仁遠乎哉','【廿九章】子曰、仁遠乎哉'),
    8: ('子曰、如有周公之才之美','【十一章】子曰、如有周公之才之美'),
    12: ('李康子患盜、問於孔子','【十八章】李康子患盜、問於孔子'),
    13: ('子曰、善人為邦百年','【十一章】子曰、善人為邦百年'),
}


def roman(text):
    values = {'I':1,'V':5,'X':10,'L':50,'C':100}
    return sum(-values[c] if i+1<len(text) and values[c]<values[text[i+1]] else values[c]
               for i,c in enumerate(text))


def chinese_number(text):
    digits = dict(zip('一二三四五六七八九',range(1,10)))
    text = text.replace('廿','二十').replace('卅','三十')
    if '十' in text:
        a,b = text.split('十')
        return digits.get(a,1)*10+digits.get(b,0)
    return int(''.join(str(digits[c]) for c in text))


def clean(data):
    digest = hashlib.sha256(data).hexdigest()
    if digest != SOURCE_SHA256:
        raise ValueError('This input differs from the checked Gutenberg 4094 file. '
                         'Inspect the edition before applying its chapter-label repairs.')
    cn = {b:[] for b in range(1,21)}
    en = {b:[] for b in range(1,21)}
    book = 0
    for line in data.decode('utf-8-sig').splitlines():
        if line.startswith('*** END OF'):
            break
        match = re.match(r'^BOOK ([IVXLC]+)\.',line)
        if match:
            book = roman(match[1])
            continue
        if not book:
            continue
        if re.fullmatch(r'\[\d+\.\d+\]',line.strip()):
            continue  # redundant digitizer locator, e.g. [17.1]
        # A Chinese book heading precedes its English BOOK label.
        if re.fullmatch(r'[\u4e00-\u9fff]+第[一二三四五六七八九十]+',line.strip()):
            continue
        (cn if re.search(r'[\u3400-\u9fff]',line) else en)[book].append(line.strip())
    rows,repairs = [],[]
    for book in range(1,21):
        zh = ''.join(cn[book])
        if book in BOUNDARIES:
            old,new = BOUNDARIES[book]
            if zh.count(old)!=1:
                raise ValueError(f'Unexpected repair anchor in book {book}')
            zh = zh.replace(old,new)
            repairs.append({'book':book,'language':'zh','before':old,'after':new,
                            'reason':'missing_or_duplicated_chapter_label; wording unchanged'})
        parts = re.split(CN_CHAPTER,zh)
        if parts[0].strip():
            raise ValueError(f'Unassigned Chinese prefix in book {book}')
        zh_ids = [chinese_number(parts[i]) for i in range(1,len(parts),2)]
        required = list(range(1,EXPECTED[book-1]+1))
        if zh_ids!=required:
            raise ValueError(f'Unexpected Chinese chapter sequence in book {book}: {zh_ids}')
        english = re.split(EN_CHAPTER,' '.join(en[book]))
        if english[0].strip() or (len(english)-1)//2!=len(required):
            raise ValueError(f'Unexpected English chapter boundaries in book {book}')
        for chapter in required:
            i = chapter*2-1
            original_english_label = english[i]
            if roman(original_english_label)!=chapter:
                repairs.append({'book':book,'language':'en','chapter':chapter,
                    'original_label':original_english_label,'repaired_number':chapter,
                    'reason':'Roman-number typo; sequence checked against Gutenberg 3330 during audit'})
            chinese = parts[i+1].strip()
            # Keep Chinese section labels, original characters and punctuation.
            translation = re.sub(r'\s+',' ',english[i+1]).strip()
            if not chinese or not translation:
                raise ValueError(f'Empty text in {book}.{chapter}')
            rows.append({'passage_id':f'LY{book:02d}.{chapter:02d}',
                'book':book,'book_title':TITLES[book-1],'chapter':chapter,
                'zh':chinese,'en':translation,'translator':'James Legge',
                'source':'https://www.gutenberg.org/ebooks/4094',
                'source_sha256':digest,'english_chapter_label_original':original_english_label,
                'quality':'structurally_aligned_pending_content_review','split':'unassigned'})
    if len(rows)!=499 or len({r['passage_id'] for r in rows})!=499:
        raise ValueError('Expected 499 unique chapter pairs')
    report = {'source_sha256':digest,'books':20,'chapter_pairs':len(rows),
        'chapter_counts':EXPECTED,'chapter_label_repairs':repairs,
        'processing':['Removed Gutenberg front/back matter, book headings and standalone digitizer locators such as [17.1].',
            'Reassembled Chinese line wraps without spaces; English wraps with spaces.',
            'Separated language streams and matched chapters within each book.',
            'Kept section markers, original wording, punctuation and rare-character descriptions.'],
        'limits':['Chapter-level alignment only; not sentence or word alignment.',
            'Not a modernized/corrected Chinese edition and not manually verified gold data.',
            'Digitizer character descriptions and other textual errors still require review.',
            'Text normalization for retrieval must be added separately, preserving originals.']}
    return rows,report


def main():
    parser = argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    project_root = Path(__file__).resolve().parent.parent
    parser.add_argument("--input", type=Path, default=project_root / "data/raw/pg4094.txt")
    parser.add_argument("--out", type=Path, default=project_root / "data/processed")
    args = parser.parse_args()
    try:
        rows,report = clean(args.input.read_bytes())
        names = ['analects_aligned.txt','parallel_passages.jsonl','cleaning_report.json']
        paths = [args.out/name for name in names]
        if any(p.exists() or p.resolve()==args.input.resolve() for p in paths):
            raise ValueError('Output exists. Choose a new --out directory to preserve previous work.')
        args.out.mkdir(parents=True,exist_ok=True)
        readable = '\n\n'.join(f"{r['passage_id']}　{r['book_title']}　第{r['chapter']}章\n"
            f"原文：{r['zh']}\n英译：{r['en']}" for r in rows)
        header = ('《论语》理雅各中英对照整理版\n'
                  '按 Gutenberg #4094 的篇章划分；只整理结构，内容待核查。\n\n')
        with paths[0].open('x',encoding='utf-8') as f:
            f.write(header+readable+'\n')
        with paths[1].open('x',encoding='utf-8') as f:
            f.writelines(json.dumps(r,ensure_ascii=False)+'\n' for r in rows)
        with paths[2].open('x',encoding='utf-8') as f:
            f.write(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
        print(f"Created {len(rows)} chapter pairs from 20 books in {args.out}")
    except (OSError,ValueError) as error:
        parser.exit(2,f'Error: {error}\n')


if __name__=='__main__':
    main()
