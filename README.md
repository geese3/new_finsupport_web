# 👥 팀장별공고관리 시스템 (웹 버전)

팀장별로 관리하는 업체들의 특성에 맞는 정부 지원 공고를 자동으로 필터링하고 관리하는 웹 기반 시스템입니다.

## 🌟 주요 기능

### 📊 대시보드
- **실시간 통계**: 팀장 수, 업체 수, 업종별/지역별 분포
- **시각화 차트**: 업종별/지역별 업체 분포 차트
- **최근 등록 업체**: 최근 등록된 업체 목록

### 👥 팀장/업체 관리
- **새 업체 등록**: 팀장별 업체 정보 등록
- **업체 목록 관리**: 검색, 필터링, 수정, 삭제 기능
- **지역별 시군구**: 동적 시군구 옵션 제공

### 🎯 맞춤 공고 생성
- **팀장별 업체 조회**: 관리 업체 목록 및 상태 확인
- **신규/기존 구분**: 업체별 맞춤 공고 제공
- **자동 필터링**: 업종/지역별 맞춤 공고 생성

### 📈 통계 및 분석
- **상세 통계**: 업종별/지역별/팀장별 상세 분석
- **데이터 내보내기**: 엑셀 형태로 통계 및 업체 목록 다운로드
- **시각화**: 다양한 차트로 데이터 분석

## 🚀 기술 스택

- **Frontend**: Streamlit
- **Backend**: Python
- **Database**: Supabase (PostgreSQL)
- **Data Processing**: Pandas, OpenPyXL
- **Visualization**: Plotly
- **Deployment**: Streamlit Cloud

## 📋 시스템 요구사항

- Python 3.7+
- 인터넷 연결 (Supabase 연동)
- 웹 브라우저

## 🔧 설치 및 실행

### 1. 저장소 클론
```bash
git clone <repository-url>
cd new_finsupport_web
```

### 2. 가상환경 생성 및 활성화
```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
# 또는
venv\Scripts\activate     # Windows
```

### 3. 패키지 설치
```bash
pip install -r requirements.txt
```

### 4. 환경 변수 설정
```bash
# .env 파일 생성 (선택사항)
echo "SUPABASE_URL=your_supabase_url" > .env
echo "SUPABASE_KEY=your_supabase_key" > .env
```

### 5. 애플리케이션 실행
```bash
streamlit run app.py
```

브라우저에서 `http://localhost:8501`로 접속하여 사용하세요.

## 🌐 웹 배포

### Streamlit Cloud 배포

1. **GitHub 저장소 생성**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/new_finsupport_web.git
   git push -u origin main
   ```

2. **Streamlit Cloud 배포**
   - [Streamlit Cloud](https://share.streamlit.io/) 접속
   - GitHub 계정으로 로그인
   - "New app" 클릭
   - 저장소 선택: `YOUR_USERNAME/new_finsupport_web`
   - Main file path: `app.py`
   - "Deploy!" 클릭

## 📊 데이터베이스 구조

### Companies 테이블
```sql
CREATE TABLE Companies (
    id SERIAL PRIMARY KEY,
    team_leader VARCHAR(100) NOT NULL,
    company_name VARCHAR(200) NOT NULL,
    industry VARCHAR(100) NOT NULL,
    area VARCHAR(50) NOT NULL,
    district VARCHAR(50) DEFAULT '전체',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### DownloadHistory 테이블
```sql
CREATE TABLE DownloadHistory (
    id SERIAL PRIMARY KEY,
    team_leader VARCHAR(100) NOT NULL,
    company_id INTEGER REFERENCES Companies(id),
    company_name VARCHAR(200) NOT NULL,
    subvention_id VARCHAR(100) NOT NULL,
    downloaded_at TIMESTAMP DEFAULT NOW()
);
```

## 🎯 사용 가이드

### 1. 업체 등록
1. **팀장/업체 관리** 메뉴 선택
2. **새 업체 등록** 탭에서 정보 입력
3. 팀장명, 업체명, 업종, 지역, 시군구 입력
4. **업체 등록** 버튼 클릭

### 2. 맞춤 공고 생성
1. **맞춤 공고 생성** 메뉴 선택
2. 팀장 선택
3. 관리 업체 목록 확인
4. **맞춤 공고 생성** 버튼 클릭

### 3. 통계 확인
1. **통계 및 분석** 메뉴 선택
2. 업종별/지역별/팀장별 통계 확인
3. 필요시 엑셀 다운로드

## 🔍 업종 및 지역 분류

### 지원 업종 (24개)
- 전체, 자동차 및 부품 판매업, 도매 및 상품 중개업
- 소매업(자동차 제외), 숙박업, 음식점업, 제조업
- 교육 서비스업, 협회 및 단체, 부동산업
- 전문/과학/기술 서비스업, 예술/스포츠/여가관련 서비스업
- 정보통신업, 농업/임업/어업, 건설업, 운수 및 창고업
- 보건업 및 사회복지 서비스업, 사업시설 관리/사업 지원/임대 서비스업
- 금융 및 보험업, 전기/가스/증기/공기 조절 공급업
- 광업, 수도/하수/폐기물 처리/원료 재생업
- 가구 내 고용활동, 공공 행정/국방/사회보장 행정
- 국제 및 외국기관

### 지원 지역 (17개 시도)
- 서울특별시, 부산광역시, 대구광역시, 인천광역시
- 광주광역시, 대전광역시, 울산광역시, 세종특별자치시
- 경기도, 충청북도, 충청남도, 전라남도
- 경상북도, 경상남도, 제주특별자치도
- 강원특별자치도, 전북특별자치도

## 🔧 고급 기능

### 자동 필터링 시스템
- **업종 매칭**: 업체 업종과 공고 업종 자동 매칭
- **지역 필터링**: 업체 지역과 공고 지역 자동 필터링
- **신규/기존 구분**: 다운로드 히스토리 기반 자동 구분

### 데이터 관리
- **중복 방지**: 동일 팀장/업체명 중복 등록 방지
- **이력 관리**: 공고 다운로드 이력 자동 저장
- **데이터 백업**: Supabase 클라우드 자동 백업

## 🐛 문제 해결

### 일반적인 문제

1. **Supabase 연결 오류**
   - 인터넷 연결 확인
   - Supabase URL/Key 확인
   - 방화벽 설정 확인

2. **업체 등록 실패**
   - 필수 항목 모두 입력 확인
   - 중복 업체 여부 확인
   - 특수문자 사용 제한

3. **차트 표시 오류**
   - 브라우저 새로고침
   - 캐시 삭제
   - 다른 브라우저 시도

### 로그 확인
```bash
# 로그 파일 위치
logs/error_YYYYMMDD.log
```

## 📞 지원

### 공식 지원
- [Streamlit 문서](https://docs.streamlit.io/)
- [Supabase 문서](https://supabase.com/docs)

### 커뮤니티 지원
- GitHub Issues
- Stack Overflow
- Streamlit 커뮤니티

## 🔄 업데이트 로그

### v1.0.0 (2025-01-29)
- 초기 웹 버전 릴리즈
- 기본 CRUD 기능 구현
- 대시보드 및 통계 기능
- Streamlit Cloud 배포 지원

## 📝 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.

## 🤝 기여하기

버그 리포트, 기능 제안, 풀 리퀘스트를 환영합니다!

---

**🎉 팀장별공고관리 시스템을 통해 효율적인 업체 관리와 맞춤형 공고 제공을 경험하세요!**
