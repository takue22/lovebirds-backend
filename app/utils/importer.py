import csv
import uuid
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from app.models import Question, QuestionPack, Base

DATABASE_URL = "sqlite:///lovebirds_dev.db"

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

def import_questions(csv_path):
    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            pack_name = row['category']
            pack = session.query(QuestionPack).filter_by(name=pack_name).first()
            if not pack:
                pack = QuestionPack(
                    id=str(uuid.uuid4()),
                    name=pack_name,
                    tier='premium' if row['is_premium']=='true' else 'free',
                    description=f"{pack_name} pack"
                )
                session.add(pack)
                session.commit()
            q = Question(
                id=str(uuid.uuid4()),
                pack_id=pack.id,
                text=row['question_text'],
                mode=row['type'],
                tone=pack_name,
                tags=pack_name,
                status_target=row['relationship_stage'],
                duration_target="",
                choices="",  # If MCQ, parse here as comma-separated
            )
            session.add(q)
        session.commit()

if __name__ == "__main__":
    import_questions("questions.csv")