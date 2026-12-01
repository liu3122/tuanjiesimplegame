# -*- coding: utf-8 -*-
"""只验证 C# 文件的语法：不带任何引用直接编译，报出来的应当全是"找不到类型"。
出现解析类错误码（CS1xxx）才是语法有问题。
用法：python -I syntax_check.py <cs 文件> ...
"""
import collections, pathlib, re, subprocess, sys, tempfile

CSC = r"C:\Program Files\dotnet\sdk\8.0.400\Roslyn\bincore\csc.dll"
PARSE_CODES = {"CS1002", "CS1003", "CS1009", "CS1010", "CS1022", "CS1026", "CS1031",
               "CS1513", "CS1514", "CS1515", "CS1519", "CS1520", "CS1525", "CS1551", "CS8xxx"}

ok = True
for f in sys.argv[1:]:
    src = pathlib.Path(f)
    with tempfile.TemporaryDirectory() as d:
        tmp = pathlib.Path(d) / src.name
        tmp.write_bytes(src.read_bytes())
        r = subprocess.run(["dotnet", CSC, "-nologo", "-target:library", f"-out:{d}/check.dll", src.name],
                           cwd=d, capture_output=True)
        text = r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
        errs = re.findall(re.escape(src.name) + r"\((\d+),(\d+)\): (error|warning) (CS\d+)", text)
        codes = collections.Counter(c for _, _, _, c in errs)
        parse = sorted(c for c in codes if c in PARSE_CODES or re.fullmatch(r"CS1[0-9]{3}", c))
        print(f"{src.name}: 共 {len(errs)} 条，错误码 {dict(codes)}")
        print(f"  语法类错误: {parse or '无'}")
        ok = ok and not parse
print("结论:", "语法通过" if ok else "有语法错误")
