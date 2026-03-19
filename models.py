from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'Users'
    UserID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Username = db.Column(db.String(50), nullable=False, unique=True)
    PasswordHash = db.Column(db.String(255), nullable=False)
    FullName = db.Column(db.String(100), nullable=False)
    Email = db.Column(db.String(100), unique=True)
    Role = db.Column(db.String(20), nullable=False) # Admin, Teacher, Student
    CreatedAt = db.Column(db.DateTime, default=datetime.utcnow)
    IsActive = db.Column(db.Boolean, default=True)

class Course(db.Model):
    __tablename__ = 'Courses'
    CourseID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    CourseName = db.Column(db.String(100), nullable=False)
    CourseCode = db.Column(db.String(10), unique=True, nullable=True) # Added for Phase 8 (e.g., ENG, MAT)
    Description = db.Column(db.String(255))

class TeacherCourse(db.Model):
    __tablename__ = 'TeacherCourses'
    TeacherCourseID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    TeacherID = db.Column(db.Integer, db.ForeignKey('Users.UserID'), nullable=False)
    CourseID = db.Column(db.Integer, db.ForeignKey('Courses.CourseID'), nullable=False)

class Class(db.Model):
    __tablename__ = 'Classes'
    ClassID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    ClassName = db.Column(db.String(50), nullable=False) # This becomes the full code like ENG-01
    CourseID = db.Column(db.Integer, db.ForeignKey('Courses.CourseID'), nullable=False)
    TeacherID = db.Column(db.Integer, db.ForeignKey('Users.UserID'), nullable=False, unique=True) # Enforce 1 Teacher : 1 Class
    CreatedDate = db.Column(db.DateTime, default=datetime.utcnow)

class Enrollment(db.Model):
    __tablename__ = 'Enrollments'
    EnrollmentID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    ClassID = db.Column(db.Integer, db.ForeignKey('Classes.ClassID'), nullable=False)
    StudentID = db.Column(db.Integer, db.ForeignKey('Users.UserID'), nullable=False)
    JoinDate = db.Column(db.DateTime, default=datetime.utcnow)

class Lesson(db.Model):
    __tablename__ = 'Lessons'
    LessonID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    CourseID = db.Column(db.Integer, db.ForeignKey('Courses.CourseID'), nullable=False)
    ClassID = db.Column(db.Integer, db.ForeignKey('Classes.ClassID'), nullable=True)
    Title = db.Column(db.String(200), nullable=False)
    Content = db.Column(db.Text)
    CreatedBy = db.Column(db.Integer, db.ForeignKey('Users.UserID'))
    CreatedDate = db.Column(db.DateTime, default=datetime.utcnow)
    Status = db.Column(db.String(20), default='Pending')

class Material(db.Model):
    __tablename__ = 'Materials'
    MaterialID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    LessonID = db.Column(db.Integer, db.ForeignKey('Lessons.LessonID'), nullable=False)
    Title = db.Column(db.String(200), nullable=True)
    FileURL = db.Column(db.String(500), nullable=False)
    Description = db.Column(db.String(255))
    UploadDate = db.Column(db.DateTime, default=datetime.utcnow)
    Status = db.Column(db.String(20), default='Pending')

class Assignment(db.Model):
    __tablename__ = 'Assignments'
    AssignmentID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    LessonID = db.Column(db.Integer, db.ForeignKey('Lessons.LessonID'), nullable=False)
    ClassID = db.Column(db.Integer, db.ForeignKey('Classes.ClassID'), nullable=True)
    Title = db.Column(db.String(200), nullable=False)
    Description = db.Column(db.Text)
    FileURL = db.Column(db.String(500), nullable=True)
    DueDate = db.Column(db.DateTime, nullable=False)
    CreatedDate = db.Column(db.DateTime, default=datetime.utcnow)

class Submission(db.Model):
    __tablename__ = 'Submissions'
    SubmissionID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    AssignmentID = db.Column(db.Integer, db.ForeignKey('Assignments.AssignmentID'), nullable=False)
    StudentID = db.Column(db.Integer, db.ForeignKey('Users.UserID'), nullable=False)
    FileURL = db.Column(db.String(500))
    SubmitDate = db.Column(db.DateTime, default=datetime.utcnow)
    Score = db.Column(db.Float, nullable=True)
    Feedback = db.Column(db.Text)

class LearningProgress(db.Model):
    __tablename__ = 'LearningProgress'
    ProgressID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    StudentID = db.Column(db.Integer, db.ForeignKey('Users.UserID'), nullable=False)
    LessonID = db.Column(db.Integer, db.ForeignKey('Lessons.LessonID'), nullable=False)
    IsViewed = db.Column(db.Boolean, default=False)
    ViewedDate = db.Column(db.DateTime, nullable=True)

class ContentApproval(db.Model):
    __tablename__ = 'ContentApproval'
    ApprovalID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    ContentType = db.Column(db.String(50)) # Lesson or Material
    ContentID = db.Column(db.Integer, nullable=False)
    ApprovedBy = db.Column(db.Integer, db.ForeignKey('Users.UserID'), nullable=False)
    ActionDate = db.Column(db.DateTime, default=datetime.utcnow)
    Action = db.Column(db.String(20)) # Approved or Rejected
    Notes = db.Column(db.String(255))
