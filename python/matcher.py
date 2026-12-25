"""
matcher.py
Resume vs Job Description Matching
"""

import re
from skills import ALL_SKILLS


def extract_jd_skills(job_description):
    """
    Extract skills from Job Description
    """

    jd = job_description.lower()

    skills = []

    for skill in ALL_SKILLS:

        if re.search(r'\b' + re.escape(skill.lower()) + r'\b', jd):
            skills.append(skill)

    return sorted(list(set(skills)))


def compare_resume(resume_skills, job_description):
    """
    Compare Resume Skills with JD Skills
    """

    jd_skills = extract_jd_skills(job_description)

    matched = []

    missing = []

    resume_lower = [s.lower() for s in resume_skills]

    for skill in jd_skills:

        if skill.lower() in resume_lower:
            matched.append(skill)
        else:
            missing.append(skill)

    if len(jd_skills) == 0:
        percentage = 0
    else:
        percentage = round(
            (len(matched) / len(jd_skills)) * 100,
            2
        )

    return {

        "match_percentage": percentage,

        "matched_skills": matched,

        "missing_skills": missing,

        "recommended_skills": missing

    }
