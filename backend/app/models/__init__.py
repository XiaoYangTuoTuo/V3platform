from app.models.user import User
from app.models.document import Document, Text
from app.models.collation import CollationRecord
from app.models.collation_history import CollationRecordHistory
from app.models.points import UserPoint
from app.models.course import Course
from app.models.student import Student
from app.models.assignment import Assignment
from app.models.version import Version, VersionRelation
from app.models.co_reading import Annotation, Note, Discussion
from app.models.ai_assistant import AIConversation, AICase
from app.models.analytics import LearningRecord, TeacherIntervention
from app.models.badge import Badge, UserBadge, PointsRule, PointsShop

__all__ = [
    "User", "Document", "Text", "CollationRecord", "CollationRecordHistory", "UserPoint", 
    "Course", "Student", "Assignment",
    "Version", "VersionRelation",
    "Annotation", "Note", "Discussion",
    "AIConversation", "AICase",
    "LearningRecord", "TeacherIntervention",
    "Badge", "UserBadge", "PointsRule", "PointsShop"
]
