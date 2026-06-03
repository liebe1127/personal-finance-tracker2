# Personal Finance Tracker

터미널에서 실행하는 개인 재무 관리 CLI 애플리케이션입니다. 객체 지향(OOP) 구조로 설계되었으며, 6개 기능 브랜치로 나뉘어 있습니다.

## 요구 사항

- Python 3.10+

## 실행

```bash
cd C:\Cursorproject
python main.py
```

## 테스트

```bash
python -m unittest tests.test_finance_tracker -v
```

## 브랜치 구조

| 브랜치 | 기능 |
|--------|------|
| `feature/1-transaction` | Transaction 클래스, 유효성 검사 |
| `feature/2-budget` | Budget 클래스, 80%/100% 알림 |
| `feature/3-search-filter` | 거래 필터 및 키워드 검색 |
| `feature/4-tracker-core` | FinanceTracker 핵심 연산, 월간 요약 |
| `feature/5-persistence-io` | JSON 저장/로드, CSV보내기, FinanceError |
| `feature/6-cli-ui-bonus` | CLI 메뉴, 테이블 출력, 보너스 기능 |

## 클래스 구조

- `Transaction` — 거래 데이터
- `Budget` — 카테고리별 월간 예산
- `FinanceTracker` — 거래·예산·리포트·파일 I/O
- `FinanceError` — 커스텀 예외
