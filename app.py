import streamlit as st
import pandas as pd
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
from openpyxl import Workbook
from openpyxl.styles import Alignment
from openpyxl.worksheet.datavalidation import DataValidation
import io
import os

from utils import (
    get_supabase_client, save_company_info, get_all_team_leaders, 
    get_team_companies, get_all_companies, delete_company, update_company,
    save_download_history, get_company_download_history, is_new_company,
    get_statistics
)
from code_map import *

# 페이지 설정
st.set_page_config(
    page_title="팀장별공고관리 시스템",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 세션 상태 초기화
if 'current_page' not in st.session_state:
    st.session_state.current_page = "대시보드"

# 사이드바 네비게이션
with st.sidebar:
    st.title("👥 팀장별공고관리")
    st.markdown("---")
    
    # 네비게이션 메뉴
    page = st.selectbox(
        "메뉴 선택",
        ["대시보드", "팀장/업체 관리", "맞춤 공고 생성", "통계 및 분석"],
        index=["대시보드", "팀장/업체 관리", "맞춤 공고 생성", "통계 및 분석"].index(st.session_state.current_page)
    )
    
    st.session_state.current_page = page
    
    st.markdown("---")
    st.markdown("**📊 시스템 정보**")
    
    # 통계 정보 표시
    stats = get_statistics()
    st.metric("총 팀장 수", stats['total_team_leaders'])
    st.metric("총 업체 수", stats['total_companies'])
    
    st.markdown("---")
    st.markdown(f"**📅 {datetime.now().strftime('%Y년 %m월 %d일')}**")

# 대시보드 페이지
if page == "대시보드":
    st.title("📊 대시보드")
    st.markdown("팀장별공고관리 시스템의 전체 현황을 확인하세요.")
    
    # 통계 데이터 가져오기
    stats = get_statistics()
    
    # 메트릭 카드
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("총 팀장 수", stats['total_team_leaders'])
    
    with col2:
        st.metric("총 업체 수", stats['total_companies'])
    
    with col3:
        total_industries = len(stats['industry_stats'])
        st.metric("등록된 업종", total_industries)
    
    with col4:
        total_areas = len(stats['area_stats'])
        st.metric("활성 지역", total_areas)
    
    # 차트 섹션
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 업종별 업체 분포")
        if stats['industry_stats']:
            industry_df = pd.DataFrame(list(stats['industry_stats'].items()), columns=['업종', '업체 수'])
            fig = px.bar(industry_df, x='업종', y='업체 수', title="업종별 등록된 업체 수")
            fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("등록된 업체가 없습니다.")
    
    with col2:
        st.subheader("🗺️ 지역별 업체 분포")
        if stats['area_stats']:
            area_df = pd.DataFrame(list(stats['area_stats'].items()), columns=['지역', '업체 수'])
            fig = px.pie(area_df, values='업체 수', names='지역', title="지역별 업체 분포")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("등록된 업체가 없습니다.")
    
    # 최근 등록된 업체 목록
    st.subheader("🆕 최근 등록된 업체")
    companies = get_all_companies()
    
    if companies:
        recent_companies = companies[:10]  # 최근 10개
        df = pd.DataFrame(recent_companies)
        df['created_at'] = pd.to_datetime(df['created_at']).dt.strftime('%Y-%m-%d %H:%M')
        
        # 필요한 컬럼만 선택
        display_df = df[['team_leader', 'company_name', 'industry', 'area', 'created_at']].copy()
        display_df.columns = ['팀장', '업체명', '업종', '지역', '등록일']
        
        st.dataframe(display_df, use_container_width=True)
    else:
        st.info("등록된 업체가 없습니다.")

# 팀장/업체 관리 페이지
elif page == "팀장/업체 관리":
    st.title("👥 팀장/업체 관리")
    
    # 탭 생성
    tab1, tab2 = st.tabs(["📝 새 업체 등록", "📋 업체 목록 관리"])
    
    with tab1:
        st.subheader("새 업체 등록")
        
        with st.form("new_company_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                team_leader = st.text_input("팀장명 *", placeholder="팀장 이름을 입력하세요")
                company_name = st.text_input("업체명 *", placeholder="업체 이름을 입력하세요")
                industry = st.selectbox("업종 *", list(INDUSTRY_CODE_MAP.keys()))
            
            with col2:
                area = st.selectbox("지역 *", list(AREA_CODE_MAP.keys()))
                
                # 지역에 따른 시군구 옵션 업데이트
                english_name = next((k for k, v in ENGLISH_AREA_CODE_MAP.items() if v == AREA_CODE_MAP.get(area)), None)
                district_map_variable = f"{english_name}_DISTRICT_CODE_MAP" if english_name else None
                district_code_map = globals().get(district_map_variable, {"전체": "00000"})
                
                district = st.selectbox("시군구", list(district_code_map.keys()))
            
            submitted = st.form_submit_button("업체 등록")
            
            if submitted:
                if team_leader and company_name and industry and area:
                    success = save_company_info(team_leader, company_name, industry, area, district)
                    if success:
                        st.success("✅ 업체가 성공적으로 등록되었습니다!")
                        st.rerun()
                    else:
                        st.error("❌ 업체 등록에 실패했습니다. 이미 존재하는 업체일 수 있습니다.")
                else:
                    st.warning("⚠️ 모든 필수 항목을 입력해주세요.")
    
    with tab2:
        st.subheader("업체 목록 관리")
        
        # 검색 및 필터링
        col1, col2, col3 = st.columns(3)
        
        with col1:
            search_team = st.selectbox("팀장 선택", ["전체"] + get_all_team_leaders())
        
        with col2:
            search_industry = st.selectbox("업종 선택", ["전체"] + list(INDUSTRY_CODE_MAP.keys()))
        
        with col3:
            search_area = st.selectbox("지역 선택", ["전체"] + list(AREA_CODE_MAP.keys()))
        
        # 업체 목록 가져오기
        companies = get_all_companies()
        
        # 필터링 적용
        if search_team != "전체":
            companies = [c for c in companies if c['team_leader'] == search_team]
        
        if search_industry != "전체":
            companies = [c for c in companies if c['industry'] == search_industry]
        
        if search_area != "전체":
            companies = [c for c in companies if c['area'] == search_area]
        
        if companies:
            # 데이터프레임 생성
            df = pd.DataFrame(companies)
            df['created_at'] = pd.to_datetime(df['created_at']).dt.strftime('%Y-%m-%d')
            
            # 표시용 컬럼 선택
            display_df = df[['team_leader', 'company_name', 'industry', 'area', 'district', 'created_at']].copy()
            display_df.columns = ['팀장', '업체명', '업종', '지역', '시군구', '등록일']
            
            # 데이터프레임 표시
            st.dataframe(display_df, use_container_width=True)
            
            # 선택된 업체 수 표시
            st.info(f"총 {len(companies)}개의 업체가 검색되었습니다.")
            
            # 업체 수정/삭제 기능
            st.subheader("업체 정보 수정/삭제")
            
            selected_company = st.selectbox(
                "수정/삭제할 업체 선택",
                [f"{c['team_leader']} - {c['company_name']}" for c in companies]
            )
            
            if selected_company:
                team_leader, company_name = selected_company.split(" - ")
                company = next((c for c in companies if c['team_leader'] == team_leader and c['company_name'] == company_name), None)
                
                if company:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if st.button("✏️ 업체 정보 수정", type="primary"):
                            st.session_state.edit_company = company
                            st.rerun()
                    
                    with col2:
                        if st.button("🗑️ 업체 삭제", type="secondary"):
                            if st.checkbox("정말 삭제하시겠습니까?"):
                                success = delete_company(company['id'])
                                if success:
                                    st.success("✅ 업체가 삭제되었습니다.")
                                    st.rerun()
                                else:
                                    st.error("❌ 업체 삭제에 실패했습니다.")
            
            # 업체 수정 폼
            if 'edit_company' in st.session_state:
                company = st.session_state.edit_company
                
                st.subheader("업체 정보 수정")
                
                with st.form("edit_company_form"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        edit_team_leader = st.text_input("팀장명", value=company['team_leader'])
                        edit_company_name = st.text_input("업체명", value=company['company_name'])
                        edit_industry = st.selectbox("업종", list(INDUSTRY_CODE_MAP.keys()), index=list(INDUSTRY_CODE_MAP.keys()).index(company['industry']))
                    
                    with col2:
                        edit_area = st.selectbox("지역", list(AREA_CODE_MAP.keys()), index=list(AREA_CODE_MAP.keys()).index(company['area']))
                        edit_district = st.text_input("시군구", value=company['district'])
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if st.form_submit_button("저장"):
                            success = update_company(
                                company['id'], edit_team_leader, edit_company_name, 
                                edit_industry, edit_area, edit_district
                            )
                            if success:
                                st.success("✅ 업체 정보가 수정되었습니다.")
                                del st.session_state.edit_company
                                st.rerun()
                            else:
                                st.error("❌ 업체 정보 수정에 실패했습니다.")
                    
                    with col2:
                        if st.form_submit_button("취소"):
                            del st.session_state.edit_company
                            st.rerun()
        
        else:
            st.info("검색 조건에 맞는 업체가 없습니다.")

# 맞춤 공고 생성 페이지
elif page == "맞춤 공고 생성":
    st.title("🎯 맞춤 공고 생성")
    st.markdown("팀장별로 관리하는 업체들의 특성에 맞는 정부 지원 공고를 생성합니다.")
    
    # 팀장 선택
    team_leaders = get_all_team_leaders()
    
    if not team_leaders:
        st.warning("⚠️ 등록된 팀장이 없습니다. 먼저 업체를 등록해주세요.")
        st.stop()
    
    selected_team_leader = st.selectbox("팀장을 선택하세요", team_leaders)
    
    if selected_team_leader:
        # 선택된 팀장의 업체 정보 표시
        companies = get_team_companies(selected_team_leader)
        
        if companies:
            st.subheader(f"📋 {selected_team_leader} 팀장의 관리 업체")
            
            # 업체 정보를 데이터프레임으로 표시
            df = pd.DataFrame(companies)
            df['is_new'] = df['id'].apply(is_new_company)
            df['status'] = df['is_new'].apply(lambda x: "🆕 신규" if x else "📋 기존")
            
            display_df = df[['company_name', 'industry', 'area', 'district', 'status']].copy()
            display_df.columns = ['업체명', '업종', '지역', '시군구', '상태']
            
            st.dataframe(display_df, use_container_width=True)
            
            # 신규/기존 업체 통계
            new_companies = [c for c in companies if is_new_company(c['id'])]
            existing_companies = [c for c in companies if not is_new_company(c['id'])]
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("총 관리 업체", len(companies))
            with col2:
                st.metric("신규 업체", len(new_companies))
            with col3:
                st.metric("기존 업체", len(existing_companies))
            
            # 맞춤 공고 생성 버튼
            if st.button("🎯 맞춤 공고 생성", type="primary"):
                with st.spinner("맞춤 공고를 생성하는 중..."):
                    # 여기에 실제 공고 생성 로직 구현
                    st.success("✅ 맞춤 공고가 생성되었습니다!")
                    
                    # 임시로 성공 메시지만 표시
                    st.info("📝 실제 공고 생성 기능은 데이터베이스 연동 후 구현됩니다.")
        
        else:
            st.warning(f"⚠️ {selected_team_leader} 팀장의 등록된 업체가 없습니다.")

# 통계 및 분석 페이지
elif page == "통계 및 분석":
    st.title("📊 통계 및 분석")
    
    # 통계 데이터 가져오기
    stats = get_statistics()
    
    # 상세 통계 차트
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 업종별 상세 통계")
        if stats['industry_stats']:
            industry_df = pd.DataFrame(list(stats['industry_stats'].items()), columns=['업종', '업체 수'])
            fig = px.bar(industry_df, x='업종', y='업체 수', title="업종별 업체 분포")
            fig.update_layout(xaxis_tickangle=-45, height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("등록된 업체가 없습니다.")
    
    with col2:
        st.subheader("🗺️ 지역별 상세 통계")
        if stats['area_stats']:
            area_df = pd.DataFrame(list(stats['area_stats'].items()), columns=['지역', '업체 수'])
            fig = px.pie(area_df, values='업체 수', names='지역', title="지역별 업체 분포")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("등록된 업체가 없습니다.")
    
    # 팀장별 업체 수 통계
    st.subheader("👥 팀장별 업체 관리 현황")
    
    companies = get_all_companies()
    if companies:
        team_leader_stats = {}
        for company in companies:
            team_leader = company['team_leader']
            if team_leader not in team_leader_stats:
                team_leader_stats[team_leader] = 0
            team_leader_stats[team_leader] += 1
        
        team_df = pd.DataFrame(list(team_leader_stats.items()), columns=['팀장', '업체 수'])
        team_df = team_df.sort_values('업체 수', ascending=False)
        
        fig = px.bar(team_df, x='팀장', y='업체 수', title="팀장별 관리 업체 수")
        fig.update_layout(xaxis_tickangle=-45, height=400)
        st.plotly_chart(fig, use_container_width=True)
        
        # 팀장별 상세 정보 테이블
        st.subheader("📋 팀장별 상세 정보")
        st.dataframe(team_df, use_container_width=True)
    
    # 데이터 내보내기 기능
    st.subheader("📤 데이터 내보내기")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📊 전체 통계 엑셀 다운로드"):
            # 통계 데이터를 엑셀로 변환
            wb = Workbook()
            ws = wb.active
            ws.title = "통계 요약"
            
            # 기본 통계
            ws['A1'] = "항목"
            ws['B1'] = "수치"
            ws['A2'] = "총 팀장 수"
            ws['B2'] = stats['total_team_leaders']
            ws['A3'] = "총 업체 수"
            ws['B3'] = stats['total_companies']
            
            # 업종별 통계
            ws['A5'] = "업종별 통계"
            ws['A6'] = "업종"
            ws['B6'] = "업체 수"
            
            row = 7
            for industry, count in stats['industry_stats'].items():
                ws[f'A{row}'] = industry
                ws[f'B{row}'] = count
                row += 1
            
            # 엑셀 파일 생성
            buffer = io.BytesIO()
            wb.save(buffer)
            buffer.seek(0)
            
            st.download_button(
                label="📥 통계 엑셀 다운로드",
                data=buffer.getvalue(),
                file_name=f"팀장별공고관리_통계_{datetime.now().strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
    
    with col2:
        if st.button("📋 전체 업체 목록 엑셀 다운로드"):
            companies = get_all_companies()
            if companies:
                df = pd.DataFrame(companies)
                df['created_at'] = pd.to_datetime(df['created_at']).dt.strftime('%Y-%m-%d %H:%M')
                
                buffer = io.BytesIO()
                with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                    df.to_excel(writer, index=False, sheet_name='전체 업체 목록')
                
                buffer.seek(0)
                
                st.download_button(
                    label="📥 업체 목록 엑셀 다운로드",
                    data=buffer.getvalue(),
                    file_name=f"팀장별공고관리_업체목록_{datetime.now().strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            else:
                st.warning("다운로드할 업체가 없습니다.")

# 푸터
st.markdown("---")
st.markdown("Made with ❤️ using Streamlit and Python")
