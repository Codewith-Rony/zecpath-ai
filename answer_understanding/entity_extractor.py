
import re


class EntityExtractor:
    """
    Extracts skills, experience, availability and salary
    information from a candidate's answer.
    """

    SKILLS = {
        "python": "Python",
        "javascript": "JavaScript",
        "typescript": "TypeScript",
        "java": "Java",
        "c++": "C++",
        "react": "React",
        "node.js": "Node.js",
        "express": "Express.js",
        "django": "Django",
        "fastapi": "FastAPI",
        "flask": "Flask",
        "mysql": "MySQL",
        "mongodb": "MongoDB",
        "postgresql": "PostgreSQL",
        "playwright": "Playwright",
        "selenium": "Selenium",
        "docker": "Docker",
        "aws": "AWS",
        "git": "Git"
    }

    def extract_skills(self, text: str) -> list[str]:
        found = []

        for keyword, skill_name in self.SKILLS.items():
            pattern = r"(?<!\w)" + re.escape(keyword) + r"(?!\w)"

            if re.search(pattern, text, re.IGNORECASE):
                found.append(skill_name)

        return found

    def extract_experience(self, text: str) -> list[str]:
        patterns = [
            r"\b\d+(?:\.\d+)?\s*\+?\s*years?\s+(?:of\s+)?experience\b",
            r"\b\d+(?:\.\d+)?\s*\+?\s*years?\s+of\s+work\b",
            r"\b(?:internship|intern|freelance|full[- ]time|part[- ]time)\b"
        ]

        matches = []

        for pattern in patterns:
            matches.extend(
                match.group(0)
                for match in re.finditer(pattern, text, re.IGNORECASE)
            )

        return list(dict.fromkeys(matches))

    def extract_availability(self, text: str) -> str | None:
        patterns = [
            r"\bimmediately\b",
            r"\b(?:available|can join)\s+(?:from\s+)?(?:immediately|now)\b",
            r"\b\d+\s*(?:days?|weeks?|months?)\b",
            r"\b(?:currently available|not available)\b"
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)

            if match:
                return match.group(0)

        return None

    def extract_salary(self, text: str) -> str | None:
        patterns = [
            r"(?:₹|rs\.?\s*)\s?\d[\d,]*(?:\.\d+)?\s*(?:lpa|lakhs?|per annum)?",
            r"\b\d+(?:\.\d+)?\s*(?:lpa|lakhs?)\b",
            r"\b\d[\d,]*(?:\.\d+)?\s*(?:per month|monthly)\b"
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)

            if match:
                return match.group(0).strip()

        return None

    def extract(self, text: str) -> dict:
        return {
            "skills": self.extract_skills(text),
            "experience": self.extract_experience(text),
            "availability": self.extract_availability(text),
            "salary_expectation": self.extract_salary(text)
        }
