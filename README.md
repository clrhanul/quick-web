# Quick Web
quick web은 실행된 디렉토리 내 파일을 바로 http로 호스팅해주는 도구입니다.
# 예제
```bash
python -m pip install .
quick-web start
```

또는 Python 파일에서 직접 실행할 수 있습니다.

```python
from quick_web import run

run(host="127.0.0.1", port=8000, dir=".")
```

또는 그냥 `quick_web.py` 파일을 실행해도 됩니다.
```bash
python quick_web.py
```

`run()`을 인자 없이 호출하면 기본 주소(`127.0.0.1:8000`)에서 현재 디렉터리를 호스팅합니다.
# 옵션

`quick-web start` 명령어에서 사용할 수 있는 옵션은 다음과 같습니다.

| 옵션 | 설명 |
|------|------|
| -H, --host <호스트> | 서버가 사용할 호스트를 지정합니다. |
| -p, --port <포트번호> | 서버가 사용할 포트 번호를 지정합니다. |
| -d, --directory <디렉토리> | 호스팅할 디렉토리를 지정합니다. 기본값은 현재 디렉토리입니다. |
| -h, --help | 도움말을 표시합니다. |

---
`이것은 AI slop 입니다.`