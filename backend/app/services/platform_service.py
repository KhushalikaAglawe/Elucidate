def recommend_platforms(job_title, employment_type):

    title = (job_title or "").lower()
    employment = (employment_type or "").lower()

    text = f"{title} {employment}"

    platforms = [
        {
            "platform": "LinkedIn",
            "url": "https://www.linkedin.com/",
            "reason": (
                "Suitable for professional networking "
                "and role-specific candidate outreach."
            ),
            "strategy": (
                "Publish a clear job advertisement and "
                "share it with relevant professional communities."
            )
        },
        {
            "platform": "Naukri",
            "url": "https://www.naukri.com/",
            "reason": (
                "A general recruitment channel for "
                "India-focused professional hiring."
            ),
            "strategy": (
                "Specify required skills, role location "
                "and compensation details."
            )
        },
        {
            "platform": "Indeed",
            "url": "https://www.indeed.com/",
            "reason": (
                "Provides an additional general job-search channel."
            ),
            "strategy": (
                "Use a recognizable job title and a "
                "concise, structured job description."
            )
        }
    ]

    if any(
        word in text
        for word in [
            "developer", "software", "engineer",
            "data scientist", "programmer"
        ]
    ):

        platforms.append({
            "platform": "Wellfound",
            "url": "https://wellfound.com/",
            "reason": (
                "An additional option when recruiting "
                "technology talent for a startup."
            ),
            "strategy": (
                "Use when the employer is a startup "
                "and can clearly describe the role."
            )
        })

    if any(
        word in text
        for word in [
            "intern", "internship", "fresher", "trainee"
        ]
    ):

        platforms.insert(0, {
            "platform": "Internshala",
            "url": "https://internshala.com/",
            "reason": (
                "A potential channel for internships "
                "and early-career opportunities."
            ),
            "strategy": (
                "Clarify duration, responsibilities "
                "and any confirmed stipend."
            )
        })

    return platforms
