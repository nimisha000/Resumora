import json
import os
from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session

from app.config.dependencies import get_db, get_current_user
from app.models.resume import Resume

from app.schemas.job_match import JobMatchRequest 
from app.models.tailored_resume import TailoredResume
from fastapi.responses import FileResponse

from app.services.resume_reconstructor.style_extractor import (
    extract_resume_style
)

from app.services.pdf_font_inspector import (
    inspect_pdf_fonts
)

from app.services.pdf_section_headers import (
    get_section_headers
)

from app.services.pdf_section_bounds import (
    find_section_bounds
)

from app.services.pdf_generator import (
    generate_tailored_pdf
)

from app.schemas.tailor_resume import (
    TailorResumeRequest
)

from app.services.openai_service import (
    tailor_resume
)


from app.services.file_parser import (
    extract_text_from_pdf,
    extract_text_from_docx
)

from app.services.ai_parser import (
    extract_email,
    extract_phone,
    extract_skills
)

from app.services.ai_scoring import (
    calculate_ats_score,
    get_role_suggestion,
    get_resume_feedback,
    match_resume_with_job
)

from app.models.parsed_resume import ParsedResume

from app.services.openai_service import (
    parse_resume_sections
)

from app.services.pdf_locator import (
    find_section_locations
)

from app.services.pdf_section_finder import (
    find_section
)

router = APIRouter()

# Store uploads inside backend/uploads
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

GENERATED_DIR = os.path.join(BASE_DIR, "generated")
os.makedirs(GENERATED_DIR, exist_ok=True)

# ==================================================
# UPLOAD RESUME
# ==================================================
@router.post("/upload")
def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        buffer.write(file.file.read())

    file_type = file.filename.split(".")[-1].lower()

    # ==================================
    # EXTRACT TEXT
    # ==================================
    if file_type == "pdf":
        text = extract_text_from_pdf(file_path)

    elif file_type == "docx":
        text = extract_text_from_docx(file_path)

    else:
        return {"error": "Only PDF and DOCX allowed"}

    # REMOVE NULL CHARACTERS
    text = str(text).replace("\x00", "")
    parsed_result = parse_resume_sections(text)

    parsed_result = parsed_result.replace(
    "```json",
    ""
    )

    parsed_result = parsed_result.replace(
    "```",
    ""
    )

    parsed_result = parsed_result.strip()

    parsed_result = json.loads(parsed_result)
    

    # ==================================
    # AI EXTRACTION
    # ==================================
    email = str(extract_email(text)).replace("\x00", "")
    phone = str(extract_phone(text)).replace("\x00", "")
    skills = str(extract_skills(text)).replace("\x00", "")

    # ==================================
    # AI SCORING
    # ==================================
    score_data = calculate_ats_score(text)

    ats_score = score_data["ats_score"]

    role = str(
        get_role_suggestion(text)
    ).replace("\x00", "")

    feedback = str(
        get_resume_feedback(ats_score)
    ).replace("\x00", "")

    # ==================================
    # SAVE TO DATABASE
    # ==================================
    resume = Resume(
        user_id=user["id"],
        filename=file.filename,
        file_path=file_path,
        file_type=file_type,

        extracted_text=text,

        email=email,
        phone=phone,
        skills=skills,

        ats_score=ats_score,
        role_suggestion=role,
        feedback=feedback
    )

    db.add(resume)
    db.commit()
    db.refresh(resume)

    parsed_resume = ParsedResume(
       resume_id=resume.id,

       summary=parsed_result.get(
           "summary",
           ""
        ),

        skills=parsed_result.get(
           "skills",
           ""
        ),

        experience=parsed_result.get(
            "experience",
            ""
        ),

        education=parsed_result.get(
            "education",
            ""
        ),

        achievements=parsed_result.get(
            "achievements",
            ""
        )
    )

    db.add(parsed_resume)
    db.commit()

    return {
        "message": "Resume uploaded successfully",
        "resume_id": resume.id,
        "user_id": user["id"],

        "email": email,
        "phone": phone,
        "skills": skills,

        "ats_score": ats_score,
        "role_suggestion": role,
        "feedback": feedback,

        "preview": text[:300]
    }


# ==================================================
# MY RESUMES
# ==================================================
@router.get("/my-resumes")
def get_my_resumes(
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    resumes = (
        db.query(Resume)
        .filter(Resume.user_id == user["id"])
        .order_by(Resume.created_at.desc())
        .all()
    )

    return {
        "count": len(resumes),
        "resumes": [
            {
                "id": r.id,
                "filename": r.filename,
                "file_type": r.file_type,
                "ats_score": r.ats_score,
                "role_suggestion": r.role_suggestion,
                "created_at": r.created_at
            }
            for r in resumes
        ]
    }


# ==================================================
# SINGLE RESUME DETAILS
# ==================================================


@router.get("/test-ai")
def test_ai():

    result = tailor_resume(
        "Python developer with FastAPI and PostgreSQL experience",
        "Looking for Backend Developer with FastAPI, PostgreSQL and REST APIs"
    )

    return {
        "result": result
    }

@router.get("/openai-check")
def openai_check():

    result = tailor_resume(
        "Python developer with FastAPI experience",
        "Looking for a FastAPI backend developer"
    )

    return {
        "result": result
    }
# ==================================================
# MATCH RESUME WITH JOB DESCRIPTION
# ==================================================
@router.post("/match-job")
def match_job(
    data: JobMatchRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    resume = (
        db.query(Resume)
        .filter(
            Resume.id == data.resume_id,
            Resume.user_id == user["id"]
        )
        .first()
    )

    if not resume:
        return {"error": "Resume not found"}

    skills = []

    if resume.skills:
        skills = [
            s.strip()
            for s in resume.skills
            .replace("[", "")
            .replace("]", "")
            .replace("'", "")
            .split(",")
            if s.strip()
        ]

    result = match_resume_with_job(
        skills,
        data.job_description
    )

    return result



@router.post("/tailor")
def tailor_resume_endpoint(
    data: TailorResumeRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    resume = (
        db.query(Resume)
        .filter(
            Resume.id == data.resume_id,
            Resume.user_id == user["id"]
        )
        .first()
    )

    if not resume:
        return {
            "error": "Resume not found"
        }
    parsed_resume = (
        db.query(ParsedResume)
        .filter(
            ParsedResume.resume_id == resume.id
        )
        .first()
    )

    if not parsed_resume:
        return {
            "error": "Parsed resume not found"
        }
    
    resume_content = f"""
    SUMMARY:
    {parsed_resume.summary}

    SKILLS:
    {parsed_resume.skills}
    """

    result = tailor_resume(
        resume_content,
        data.job_description
    )   

    print("OPENAI RESPONSE:")
    print(result)

    result = result.replace("```json", "")
    result = result.replace("```", "")
    result = result.strip()

    try:
        parsed_result = json.loads(result)

    except Exception as e:

        print("AI JSON ERROR:")
        print(e)

        return {
            "error": "AI returned invalid JSON",
            "raw_response": result
       }

    tailored_resume_text = f"""
    {parsed_result["summary"]}

    {", ".join(parsed_result["skills"])}
    """

    score_result = calculate_ats_score(
        tailored_resume_text
    )

    tailored_ats_score = score_result[
        "ats_score"
    ]

    existing_versions = (
        db.query(TailoredResume)
        .filter(
            TailoredResume.resume_id == resume.id
        )
        .count()
    )

    version_number = existing_versions + 1
    
    pdf_path = os.path.join(
        GENERATED_DIR,
        f"resume_{resume.id}_v{version_number}.pdf"
    )

    generate_tailored_pdf(
    pdf_path,

    parsed_result["summary"],

    ", ".join(
        parsed_result["skills"]
    ),

    parsed_resume.experience,

    parsed_resume.education,

    parsed_resume.achievements
    )

    tailored_resume = TailoredResume(
        user_id=user["id"],

        resume_id=resume.id,

        version_number=version_number,

        job_description=data.job_description,

        original_ats_score=resume.ats_score,

        tailored_ats_score=tailored_ats_score,
 
        tailored_summary=parsed_result["summary"],

        tailored_skills=", ".join(parsed_result["skills"]),

        generated_pdf_path=pdf_path
        

     )
    db.add(tailored_resume)
    db.commit()
    db.refresh(tailored_resume)

    return {
    "tailored_resume_id": tailored_resume.id,

    "resume_id": resume.id,

    "version": version_number,

    "original_ats_score":
        resume.ats_score,

    "tailored_ats_score":
    tailored_ats_score,

    "summary":
        parsed_result["summary"],

    "skills":
        parsed_result["skills"],

    "pdf_path":
        pdf_path
}

@router.get("/download-tailored/{tailored_resume_id}")
def download_tailored_resume(
    tailored_resume_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    tailored_resume = (
        db.query(TailoredResume)
        .filter(
            TailoredResume.id == tailored_resume_id
        )
        .first()
    )

    if not tailored_resume:
        return {
            "error": "Tailored resume not found"
        }
    
    if tailored_resume.user_id != user["id"]:
         return {
             "error": "Unauthorized"
    }

    return FileResponse(
        path=tailored_resume.generated_pdf_path,
        media_type="application/pdf",
        filename=f"resume_v{tailored_resume.version_number}.pdf"
    )

@router.get("/tailored/{tailored_resume_id}")
def get_tailored_resume(
    tailored_resume_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    resume = (
        db.query(TailoredResume)
        .filter(
            TailoredResume.id == tailored_resume_id
        )
        .first()
    )

    if not resume:
        return {
            "error": "Tailored resume not found"
        }
    
    if resume.user_id != user["id"]:
        return {
           "error": "Unauthorized"
    }

    return {
        "id": resume.id,
        "resume_id": resume.resume_id,
        "version": resume.version_number,
        "job_description": resume.job_description,
        "original_ats_score": resume.original_ats_score,
        "tailored_ats_score": resume.tailored_ats_score,
        "summary": resume.tailored_summary,
        "skills": resume.tailored_skills,
        "pdf_path": resume.generated_pdf_path,
        "created_at": resume.created_at
    }

@router.get("/pdf-locations/{resume_id}")
def pdf_locations(
    resume_id: int,
    db: Session = Depends(get_db)
):

    resume = (
        db.query(Resume)
        .filter(
            Resume.id == resume_id
        )
        .first()
    )

    if not resume:
        return {
            "error": "Resume not found"
        }

    return find_section_locations(
        resume.file_path
    )

@router.get("/download-original/{resume_id}")
def download_original_resume(
    resume_id: int,
    db: Session = Depends(get_db)
):
    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id)
        .first()
    )

    if not resume:
        return {
            "error": "Resume not found"
        }

    return FileResponse(
        path=resume.file_path,
        filename=resume.filename,
        media_type="application/octet-stream"
    )

@router.get("/{resume_id}/versions")
def get_resume_versions(
    resume_id: int,
    db: Session = Depends(get_db)
):

    versions = (
        db.query(TailoredResume)
        .filter(
            TailoredResume.resume_id == resume_id
        )
        .order_by(
            TailoredResume.version_number.desc()
        )
        .all()
    )

    return {
        "resume_id": resume_id,
        "count": len(versions),
        "versions": [
            {
                "tailored_resume_id": v.id,
                "version": v.version_number,
                "original_ats_score": v.original_ats_score,
                "tailored_ats_score": v.tailored_ats_score,
                "created_at": v.created_at
            }
            for v in versions
        ]
    }

@router.get("/compare/{tailored_resume_id}")
def compare_resume(
    tailored_resume_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    tailored = (
        db.query(TailoredResume)
        .filter(
            TailoredResume.id == tailored_resume_id
        )
        .first()
    )

    if not tailored:
        return {
            "error": "Tailored resume not found"
        }
    
    if tailored.user_id != user["id"]:
        return {
            "error": "Unauthorized"
    }

    original = (
        db.query(Resume)
        .filter(
            Resume.id == tailored.resume_id
        )
        .first()
    )

    if not original:
        return {
            "error": "Original resume not found"
        }

    return {
        "resume_id": original.id,

        "original_ats_score":
            original.ats_score,

        "tailored_ats_score":
            tailored.tailored_ats_score,

        "original_skills":
            original.skills,

        "tailored_skills":
            tailored.tailored_skills,

        "tailored_summary":
            tailored.tailored_summary
    }

@router.delete("/tailored/{tailored_resume_id}")
def delete_tailored_resume(
    tailored_resume_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    resume = (
        db.query(TailoredResume)
        .filter(
            TailoredResume.id == tailored_resume_id
        )
        .first()
    )

    if not resume:
        return {
            "error": "Tailored resume not found"
        }
    
    if resume.user_id != user["id"]:
        return {
             "error": "Unauthorized"
    }

    if (
        resume.generated_pdf_path
        and
        os.path.exists(
            resume.generated_pdf_path
        )
    ):
        os.remove(
            resume.generated_pdf_path
        )

    db.delete(resume)
    db.commit()

    return {
        "message":
            "Tailored resume deleted"
    }

@router.delete("/{resume_id}")
def delete_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    resume = (
        db.query(Resume)
        .filter(
            Resume.id == resume_id
        )
        .first()
    )

    if not resume:
        return {
            "error": "Resume not found"
        }
    
    if resume.user_id != user["id"]:
        return {
           "error": "Unauthorized"
    }
    versions = (
        db.query(TailoredResume)
        .filter(
            TailoredResume.resume_id
            == resume.id
        )
        .all()
    )

    for version in versions:

        if (
            version.generated_pdf_path
            and
            os.path.exists(
                version.generated_pdf_path
            )
        ):
            os.remove(
                version.generated_pdf_path
            )

        db.delete(version)

    if (
        resume.file_path
        and
        os.path.exists(
            resume.file_path
        )
    ):
        os.remove(
            resume.file_path
        )

    db.delete(resume)

    db.commit()

    return {
        "message":
            "Resume deleted"
    }

@router.get("/find-section/{resume_id}")
def find_pdf_section(
    resume_id: int,
    db: Session = Depends(get_db)
):

    resume = (
        db.query(Resume)
        .filter(
            Resume.id == resume_id
        )
        .first()
    )

    if not resume:
        return {
            "error": "Resume not found"
        }

    objective = find_section(
        resume.file_path,
        "Objective"
    )

    skills = find_section(
        resume.file_path,
        "Technical Skills"
    )

    return {
        "objective": objective,
        "technical_skills": skills
    }

@router.get("/section-bounds/{resume_id}")
def section_bounds(
    resume_id: int,
    db: Session = Depends(get_db)
):

    resume = (
        db.query(Resume)
        .filter(
            Resume.id == resume_id
        )
        .first()
    )

    if not resume:
        return {
            "error": "Resume not found"
        }

    objective = find_section_bounds(
        resume.file_path,
        "Objective",
        "Education"
    )

    skills = find_section_bounds(
        resume.file_path,
        "Technical Skills",
        "Academic Projects"
    )

    return {
        "objective": objective,
        "technical_skills": skills
    }
@router.get("/style-profile/{resume_id}")
def style_profile(
    resume_id: int,
    db: Session = Depends(get_db)
):

    resume = (
        db.query(Resume)
        .filter(
            Resume.id == resume_id
        )
        .first()
    )

    if not resume:
        return {
            "error": "Resume not found"
        }

    return extract_resume_style(
        resume.file_path
    )
@router.get("/headers/{resume_id}")
def headers(
    resume_id: int,
    db: Session = Depends(get_db)
):

    resume = (
        db.query(Resume)
        .filter(
            Resume.id == resume_id
        )
        .first()
    )

    if not resume:
        return {
            "error": "Resume not found"
        }

    return get_section_headers(
        resume.file_path
    )

@router.get("/font-inspector/{resume_id}")
def font_inspector(
    resume_id: int,
    db: Session = Depends(get_db)
):

    resume = (
        db.query(Resume)
        .filter(
            Resume.id == resume_id
        )
        .first()
    )

    if not resume:
        return {
            "error": "Resume not found"
        }

    return inspect_pdf_fonts(
        resume.file_path
    )

@router.get("/dashboard")
def dashboard(
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    resumes = (
        db.query(Resume)
        .filter(
        Resume.user_id == user["id"]
        )
        .all()
    )

    tailored = (
        db.query(TailoredResume)
        .filter(
        TailoredResume.user_id == user["id"]
        )
        .all()
    )

    total_resumes = len(resumes)

    total_versions = len(tailored)

    avg_score = 0

    if resumes:
        avg_score = round(
            sum(
                r.ats_score or 0
                for r in resumes
            ) / total_resumes,
            2
        )

    return {
        "total_resumes":
            total_resumes,

        "total_tailored_versions":
            total_versions,

        "average_ats_score":
            avg_score
    }

@router.get("/tailored-resumes")
def get_tailored_resumes(
    db: Session = Depends(get_db)
):
    resumes = (
        db.query(TailoredResume)
        .order_by(
            TailoredResume.created_at.desc()
        )
        .all()
    )

    return {
        "count": len(resumes),
        "resumes": [
            {
                "id": r.id,
                "resume_id": r.resume_id,
                "version": r.version_number,
                "original_ats_score": r.original_ats_score,
                "tailored_ats_score": r.tailored_ats_score,
                "created_at": r.created_at
            }
            for r in resumes
        ]
    }

@router.get("/parsed/{resume_id}")
def get_parsed_resume(
    resume_id: int,
    db: Session = Depends(get_db)
):

    parsed_resume = (
        db.query(ParsedResume)
        .filter(
            ParsedResume.resume_id == resume_id
        )
        .first()
    )

    if not parsed_resume:
        return {
            "error": "Parsed resume not found"
        }

    return {
        "resume_id": parsed_resume.resume_id,
        "summary": parsed_resume.summary,
        "skills": parsed_resume.skills,
        "experience": parsed_resume.experience,
        "education": parsed_resume.education,
        "achievements": parsed_resume.achievements
    }

@router.get("/{resume_id}")
def get_resume_by_id(
    resume_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    resume = (
        db.query(Resume)
        .filter(
            Resume.id == resume_id,
            Resume.user_id == user["id"]
        )
        .first()
    )

    if not resume:
        return {"error": "Resume not found"}

    return {
        "id": resume.id,
        "filename": resume.filename,
        "file_type": resume.file_type,

        "email": resume.email,
        "phone": resume.phone,
        "skills": resume.skills,

        "ats_score": resume.ats_score,
        "role_suggestion": resume.role_suggestion,
        "feedback": resume.feedback,

        "created_at": resume.created_at,

        "preview": resume.extracted_text[:1000]
    }

