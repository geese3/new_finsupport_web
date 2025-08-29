import os
import logging
from datetime import datetime, timedelta
from supabase import create_client, Client
from code_map import *

# Supabase 설정
SUPABASE_URL = "https://iqbfrlvujjkuluuofyjn.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlxYmZybHZ1amprdWx1dW9meWpuIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NDc3OTk5OTcsImV4cCI6MjA2MzM3NTk5N30.ikcYxfp5IveUafZwRsVOhlXqXJ3jqae9hsWIWB5lF80"

# Supabase 클라이언트 생성
def get_supabase_client():
    return create_client(SUPABASE_URL, SUPABASE_KEY)

# 로그 파일 설정
def setup_logging():
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    log_filename = f"logs/error_{datetime.today().strftime('%Y%m%d')}.log"
    logging.basicConfig(
        filename=log_filename,
        filemode="a",
        format="%(asctime)s - %(levelname)s - %(message)s",
        level=logging.ERROR,
        encoding="utf-8"
    )

# 업체 정보 저장
def save_company_info(team_leader, company_name, industry, area, district):
    try:
        supabase = get_supabase_client()
        
        # 중복 체크
        existing = supabase.table("Companies").select("*").eq("team_leader", team_leader).eq("company_name", company_name).execute()
        
        if existing.data:
            return False  # 이미 존재하는 업체
        
        # 새 업체 정보 저장
        company_data = {
            "team_leader": team_leader,
            "company_name": company_name,
            "industry": industry,
            "area": area,
            "district": district,
            "created_at": datetime.now().isoformat()
        }
        
        result = supabase.table("Companies").insert(company_data).execute()
        return True if result.data else False
        
    except Exception as e:
        logging.error(f"업체 정보 저장 중 오류: {e}")
        return False

# 모든 팀장 목록 가져오기
def get_all_team_leaders():
    try:
        supabase = get_supabase_client()
        result = supabase.table("Companies").select("team_leader").execute()
        
        team_leaders = list(set([item['team_leader'] for item in result.data]))
        return sorted(team_leaders)
        
    except Exception as e:
        logging.error(f"팀장 목록 조회 중 오류: {e}")
        return []

# 팀장별 업체 목록 가져오기
def get_team_companies(team_leader):
    try:
        supabase = get_supabase_client()
        result = supabase.table("Companies").select("*").eq("team_leader", team_leader).execute()
        return result.data
        
    except Exception as e:
        logging.error(f"팀장별 업체 조회 중 오류: {e}")
        return []

# 모든 업체 목록 가져오기
def get_all_companies():
    try:
        supabase = get_supabase_client()
        result = supabase.table("Companies").select("*").order("created_at", desc=True).execute()
        return result.data
        
    except Exception as e:
        logging.error(f"전체 업체 조회 중 오류: {e}")
        return []

# 업체 삭제
def delete_company(company_id):
    try:
        supabase = get_supabase_client()
        result = supabase.table("Companies").delete().eq("id", company_id).execute()
        return True if result.data else False
        
    except Exception as e:
        logging.error(f"업체 삭제 중 오류: {e}")
        return False

# 업체 정보 업데이트
def update_company(company_id, team_leader, company_name, industry, area, district):
    try:
        supabase = get_supabase_client()
        
        update_data = {
            "team_leader": team_leader,
            "company_name": company_name,
            "industry": industry,
            "area": area,
            "district": district,
            "updated_at": datetime.now().isoformat()
        }
        
        result = supabase.table("Companies").update(update_data).eq("id", company_id).execute()
        return True if result.data else False
        
    except Exception as e:
        logging.error(f"업체 정보 업데이트 중 오류: {e}")
        return False

# 다운로드 히스토리 저장
def save_download_history(team_leader, company_id, company_name, subvention_ids):
    try:
        supabase = get_supabase_client()
        
        for subvention_id in subvention_ids:
            history_data = {
                "team_leader": team_leader,
                "company_id": company_id,
                "company_name": company_name,
                "subvention_id": subvention_id,
                "downloaded_at": datetime.now().isoformat()
            }
            
            supabase.table("DownloadHistory").insert(history_data).execute()
        
        return True
        
    except Exception as e:
        logging.error(f"다운로드 히스토리 저장 중 오류: {e}")
        return False

# 업체별 다운로드 히스토리 가져오기
def get_company_download_history(company_id):
    try:
        supabase = get_supabase_client()
        result = supabase.table("DownloadHistory").select("subvention_id").eq("company_id", company_id).execute()
        
        return [item['subvention_id'] for item in result.data]
        
    except Exception as e:
        logging.error(f"다운로드 히스토리 조회 중 오류: {e}")
        return []

# 신규 업체 여부 확인
def is_new_company(company_id):
    try:
        supabase = get_supabase_client()
        result = supabase.table("DownloadHistory").select("subvention_id").eq("company_id", company_id).execute()
        
        # 다운로드 히스토리가 없으면 신규 업체
        return len(result.data) == 0
        
    except Exception as e:
        logging.error(f"신규 업체 확인 중 오류: {e}")
        return True  # 오류 시 신규 업체로 간주

# 통계 데이터 가져오기
def get_statistics():
    try:
        supabase = get_supabase_client()
        
        # 전체 업체 수
        companies_result = supabase.table("Companies").select("id", count="exact").execute()
        total_companies = companies_result.count if companies_result.count else 0
        
        # 전체 팀장 수
        team_leaders_result = supabase.table("Companies").select("team_leader").execute()
        total_team_leaders = len(set([item['team_leader'] for item in team_leaders_result.data]))
        
        # 업종별 통계
        industry_result = supabase.table("Companies").select("industry").execute()
        industry_stats = {}
        for item in industry_result.data:
            industry = item['industry']
            industry_stats[industry] = industry_stats.get(industry, 0) + 1
        
        # 지역별 통계
        area_result = supabase.table("Companies").select("area").execute()
        area_stats = {}
        for item in area_result.data:
            area = item['area']
            area_stats[area] = area_stats.get(area, 0) + 1
        
        return {
            "total_companies": total_companies,
            "total_team_leaders": total_team_leaders,
            "industry_stats": industry_stats,
            "area_stats": area_stats
        }
        
    except Exception as e:
        logging.error(f"통계 데이터 조회 중 오류: {e}")
        return {
            "total_companies": 0,
            "total_team_leaders": 0,
            "industry_stats": {},
            "area_stats": {}
        }
