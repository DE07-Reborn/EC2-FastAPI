from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import OperationalError
import os

# 환경 변수에서 데이터베이스 연결 정보 가져오기
# RDS 환경에서 PostgreSQL 엔드포인트와 연결 정보 가져오기
DB_HOST = os.getenv('POSTGRES_HOST', 'team2-postgres.ch4xfyi6stod.ap-northeast-2.rds.amazonaws.com')
DB_PORT = os.getenv('POSTGRES_PORT', '5432')
DB_NAME = os.getenv('POSTGRES_DB', 'postgres')
DB_USER = os.getenv('POSTGRES_USER', 'team2_admin')
DB_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'Team2_postgres!')
POSTGRES_SSLMODE = os.getenv('POSTGRES_SSLMODE', 'require')  # SSL 연결을 위한 환경 변수

# DATABASE_URL을 환경 변수에서 설정, 없으면 연결 정보로 설정
DATABASE_URL = os.getenv(
    'DATABASE_URL',
    f'postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?sslmode={POSTGRES_SSLMODE}'
)

print(f"데이터베이스 연결 시도: {DB_USER}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

# SQLAlchemy 엔진 생성
# pool_pre_ping=True: 연결이 끊어졌을 때 자동으로 재연결 시도
# echo=True: SQL 쿼리 로깅 (디버깅용, 프로덕션에서는 False)
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    echo=False  # SQL 쿼리 로깅 (필요시 True로 변경)
)

# 세션 팩토리 생성
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base 클래스
Base = declarative_base()


# 데이터베이스 연결 테스트
def test_connection():
    """데이터베이스 연결 테스트"""
    try:
        from sqlalchemy import text
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            print("✅ PostgreSQL 데이터베이스 연결 성공")
            return True
    except OperationalError as e:
        print(f"❌ PostgreSQL 데이터베이스 연결 실패: {e}")
        print(f"   연결 정보: {DB_USER}@{DB_HOST}:{DB_PORT}/{DB_NAME}")
        print("   도커 네트워크에서 PostgreSQL 컨테이너가 실행 중인지 확인하세요.")
        return False
    except Exception as e:
        print(f"❌ 데이터베이스 연결 오류: {e}")
        return False


# 데이터베이스 세션 의존성
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

