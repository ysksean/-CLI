# TODOS

## v2 Features

### --regret 플래그
- **What:** `gemma list --regret` 밤 11시 이후 ₩50,000+ 지출 필터
- **Why:** 충동구매 패턴 파악. 친구한테 보여주면 "나도 쓰고 싶다" 할 기능
- **Effort:** S (CC ~10분)
- **Priority:** P3
- **Depends on:** v1 완성 후
- **Implementation:** WHERE 조건에 `strftime('%H', created_at) >= '23'` + `amount >= 50000` 추가
