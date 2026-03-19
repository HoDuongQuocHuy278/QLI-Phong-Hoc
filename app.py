from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
from models import db, User, Course, Class, Enrollment, Lesson, Material, Assignment, Submission, LearningProgress, ContentApproval, TeacherCourse
import os
from werkzeug.utils import secure_filename
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'
base_dir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(base_dir, 'app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

UPLOAD_FOLDER = os.path.join(base_dir, 'static', 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

db.init_app(app)

def get_current_user():
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None

@app.context_processor
def inject_user():
    return dict(current_user=get_current_user())

def login_required(role=None):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user = get_current_user()
            if not user:
                return redirect(url_for('login'))
            if role and user.Role != role:
                flash('Bạn không có quyền truy cập trang này.', 'danger')
                return redirect(url_for('home'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route('/')
def home():
    user = get_current_user()
    if user:
        if user.Role == 'Admin': return redirect(url_for('admin_dashboard'))
        elif user.Role == 'Teacher': return redirect(url_for('teacher_dashboard'))
        elif user.Role == 'Student': return redirect(url_for('student_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(Username=username).first()
        if user and user.PasswordHash == password and user.IsActive:
            session['user_id'] = user.UserID
            session['role'] = user.Role
            flash(f'Chào mừng, {user.FullName}!', 'success')
            return redirect(url_for('home'))
        flash('Thông tin đăng nhập không chính xác.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Đã đăng xuất.', 'info')
    return redirect(url_for('login'))

@app.route('/download/<path:filename>')
@login_required()
def download_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)

# --- ADMIN ROUTES ---
@app.route('/admin')
@login_required('Admin')
def admin_dashboard():
    users = User.query.all()
    courses = Course.query.all()
    classes = Class.query.all()
    enrollments = Enrollment.query.all()
    
    # Data for JS filtering
    enrollments_data = [{
        'id': e.EnrollmentID,
        'student_id': e.StudentID,
        'class_id': e.ClassID,
        'class_name': Class.query.get(e.ClassID).ClassName if Class.query.get(e.ClassID) else "N/A"
    } for e in enrollments]
    
    classes_data = [{
        'id': c.ClassID,
        'name': c.ClassName,
        'course_id': c.CourseID
    } for c in classes]

    class_map = {c.ClassID: c for c in classes}
    user_map = {u.UserID: u for u in users}
    
    return render_template('admin.html', users=users, courses=courses, classes=classes, 
                           enrollments=enrollments, enrollments_data=enrollments_data, 
                           classes_data=classes_data, class_map=class_map, user_map=user_map)

@app.route('/admin/add_user', methods=['POST'])
@login_required('Admin')
def admin_add_user():
    username = request.form.get('username')
    password = request.form.get('password')
    fullname = request.form.get('fullname')
    role = request.form.get('role')
    if User.query.filter_by(Username=username).first():
        flash('Tên đăng nhập đã tồn tại!', 'danger')
    else:
        new_user = User(Username=username, PasswordHash=password, FullName=fullname, Role=role)
        db.session.add(new_user)
        db.session.commit()
        flash('Thêm người dùng thành công!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/create_class', methods=['POST'])
@login_required('Admin')
def admin_create_class():
    num_class = request.form.get('classname')
    course_id = request.form.get('course_id')
    teacher_id = request.form.get('teacher_id')
    
    course = Course.query.get(course_id)
    if not course:
        flash('Môn học không tồn tại.', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    existing = Class.query.filter_by(TeacherID=teacher_id).first()
    if existing:
        flash(f'Giáo viên này đã được phân vào lớp {existing.ClassName}. Mỗi giáo viên chỉ được ở 1 lớp.', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    full_classname = f"{course.CourseCode}-{num_class}"
    
    new_class = Class(ClassName=full_classname, CourseID=course_id, TeacherID=teacher_id)
    db.session.add(new_class)
    db.session.commit()
    flash(f'Tạo lớp {full_classname} thành công!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/enroll_student', methods=['POST'])
@login_required('Admin')
def admin_enroll_student():
    student_id = request.form.get('student_id')
    class_id = request.form.get('class_id')
    
    # Check if already enrolled in this class
    existing = Enrollment.query.filter_by(StudentID=student_id, ClassID=class_id).first()
    if existing:
        flash('Học sinh này đã có trong lớp này.', 'warning')
    else:
        new_enrollment = Enrollment(StudentID=student_id, ClassID=class_id)
        db.session.add(new_enrollment)
        db.session.commit()
        flash('Ghi danh học sinh thành công!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/move_student', methods=['POST'])
@login_required('Admin')
def admin_move_student():
    student_id = request.form.get('student_id')
    old_class_id = request.form.get('old_class_id')
    new_class_id = request.form.get('new_class_id')
    
    enrollment = Enrollment.query.filter_by(StudentID=student_id, ClassID=old_class_id).first()
    if enrollment:
        # Check if already in the new class
        already_there = Enrollment.query.filter_by(StudentID=student_id, ClassID=new_class_id).first()
        if already_there:
            flash('Học sinh đã có mặt ở lớp đích.', 'warning')
        else:
            enrollment.ClassID = new_class_id
            db.session.commit()
            flash('Đã chuyển lớp cho học sinh thành công!', 'success')
    else:
        flash('Không tìm thấy thông tin ghi danh cũ.', 'danger')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/unenroll_student/<int:id>')
@login_required('Admin')
def admin_unenroll_student(id):
    enrollment = Enrollment.query.get_or_404(id)
    db.session.delete(enrollment)
    db.session.commit()
    flash('Đã xóa học sinh khỏi lớp.', 'info')
    return redirect(url_for('admin_dashboard'))

# --- TEACHER ROUTES ---
@app.route('/teacher')
@login_required('Teacher')
def teacher_dashboard():
    user = get_current_user()
    classes = Class.query.filter_by(TeacherID=user.UserID).all()
    
    active_class_id = request.args.get('class_id', type=int)
    if not active_class_id and classes:
        active_class_id = classes[0].ClassID
    
    current_class = Class.query.get(active_class_id) if active_class_id else None
    
    lessons = Lesson.query.filter_by(ClassID=active_class_id).all() if active_class_id else []
    assignments = Assignment.query.filter_by(ClassID=active_class_id).all() if active_class_id else []
    submissions = Submission.query.join(Assignment).filter(Assignment.ClassID == active_class_id).all() if active_class_id else []
    
    return render_template('teacher.html', classes=classes, active_class_id=active_class_id, current_class=current_class, lessons=lessons, assignments=assignments, submissions=submissions)

@app.route('/teacher/create_lesson', methods=['POST'])
@login_required('Teacher')
def teacher_create_lesson():
    class_id = request.form.get('class_id')
    title = request.form.get('title')
    content = request.form.get('content')
    current_class = Class.query.get(class_id)
    
    if current_class:
        lesson = Lesson(CourseID=current_class.CourseID, ClassID=class_id, Title=title, Content=content, CreatedBy=get_current_user().UserID, Status='Approved')
        db.session.add(lesson)
        db.session.commit()
        
        materials = request.files.getlist('files')
        for file in materials:
            if file and file.filename:
                filename = secure_filename(file.filename)
                save_name = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], save_name))
                m = Material(LessonID=lesson.LessonID, Title=filename, FileURL=save_name, Status='Approved')
                db.session.add(m)
        
        db.session.commit()
        flash('Đã tạo bài giảng!', 'success')
    return redirect(url_for('teacher_dashboard', class_id=class_id))

@app.route('/teacher/delete_lesson/<int:lesson_id>')
@login_required('Teacher')
def teacher_delete_lesson(lesson_id):
    lesson = Lesson.query.get_or_404(lesson_id)
    class_id = lesson.ClassID
    Material.query.filter_by(LessonID=lesson_id).delete()
    db.session.delete(lesson)
    db.session.commit()
    flash('Đã xóa bài giảng.', 'info')
    return redirect(url_for('teacher_dashboard', class_id=class_id))

@app.route('/teacher/create_assignment', methods=['POST'])
@login_required('Teacher')
def teacher_create_assignment():
    class_id = request.form.get('class_id')
    lesson_id = request.form.get('lesson_id')
    title = request.form.get('title')
    description = request.form.get('description')
    due_datetime_str = request.form.get('due_date')
    file = request.files.get('file')
    
    if title and due_datetime_str:
        due_date = datetime.strptime(due_datetime_str, '%Y-%m-%dT%H:%M')
        file_url = None
        if file and file.filename:
            filename = secure_filename(file.filename)
            file_url = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_task_{filename}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], file_url))
            
        assignment = Assignment(LessonID=lesson_id, ClassID=class_id, Title=title, Description=description, DueDate=due_date, FileURL=file_url)
        db.session.add(assignment)
        db.session.commit()
        flash('Đã giao bài tập!', 'success')
    return redirect(url_for('teacher_dashboard', class_id=class_id))

@app.route('/teacher/delete_assignment/<int:id>')
@login_required('Teacher')
def teacher_delete_assignment(id):
    a = Assignment.query.get_or_404(id)
    class_id = a.ClassID
    db.session.delete(a)
    db.session.commit()
    flash('Đã xóa bài tập.', 'info')
    return redirect(url_for('teacher_dashboard', class_id=class_id))

# --- STUDENT ROUTES ---
@app.route('/student')
@login_required('Student')
def student_dashboard():
    user = get_current_user()
    enrollments = Enrollment.query.filter_by(StudentID=user.UserID).all()
    class_ids = [e.ClassID for e in enrollments]
    classes = Class.query.filter(Class.ClassID.in_(class_ids)).all() if class_ids else []
    
    active_class_id = request.args.get('class_id', type=int)
    if not active_class_id and classes:
        active_class_id = classes[0].ClassID
    
    lessons = Lesson.query.filter_by(ClassID=active_class_id).all() if active_class_id else []
    materials = Material.query.join(Lesson).filter(Lesson.ClassID==active_class_id, Material.Status=='Approved').all() if active_class_id else []
    assignments = Assignment.query.filter_by(ClassID=active_class_id).all() if active_class_id else []
    
    now = datetime.now()
    my_submissions = {s.AssignmentID: s for s in Submission.query.filter_by(StudentID=user.UserID).all()}
    
    return render_template('student.html', classes=classes, active_class_id=active_class_id, lessons=lessons, materials=materials, assignments=assignments, my_submissions=my_submissions, now=now)

@app.route('/student/submit_assignment', methods=['POST'])
@login_required('Student')
def student_submit_assignment():
    user = get_current_user()
    assignment_id = request.form.get('assignment_id')
    assignment = Assignment.query.get_or_404(assignment_id)
    
    if datetime.now() > assignment.DueDate:
        flash('Đã hết hạn nộp bài!', 'danger')
        return redirect(url_for('student_dashboard', class_id=assignment.ClassID))
    
    existing = Submission.query.filter_by(AssignmentID=assignment_id, StudentID=user.UserID).first()
    if existing:
        flash('Bạn đã nộp bài rồi.', 'warning')
        return redirect(url_for('student_dashboard', class_id=assignment.ClassID))
    
    file = request.files.get('file')
    if file and file.filename:
        filename = secure_filename(file.filename)
        save_name = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_sub_{user.Username}_{filename}"
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], save_name))
        submission = Submission(AssignmentID=assignment_id, StudentID=user.UserID, FileURL=save_name)
        db.session.add(submission)
        db.session.commit()
        flash('Nộp bài thành công!', 'success')
    return redirect(url_for('student_dashboard', class_id=assignment.ClassID))

if __name__ == '__main__':
    with app.app_context():
        db.drop_all() 
        db.create_all()
        
        # --- SEED DATA ---
        admin = User(Username='admin', PasswordHash='123456', FullName='Lê Admin', Role='Admin')
        t1 = User(Username='teacher1', PasswordHash='123456', FullName='Nguyễn Văn Toán', Role='Teacher')
        t2 = User(Username='teacher2', PasswordHash='123456', FullName='Trần Thị Tin', Role='Teacher')
        s1 = User(Username='student1', PasswordHash='123456', FullName='Phạm Học Sinh A', Role='Student')
        db.session.add_all([admin, t1, t2, s1])
        db.session.commit()
        
        # Subjects with Codes
        c1 = Course(CourseName='Tiếng Anh', CourseCode='ENG', Description='Học Tiếng Anh giao tiếp')
        c2 = Course(CourseName='Toán học', CourseCode='MAT', Description='Đại số và Giải tích')
        db.session.add_all([c1, c2])
        db.session.commit()
        
        # Classes following pattern SubjectCode-XX
        cls1 = Class(ClassName='ENG-01', CourseID=c1.CourseID, TeacherID=t2.UserID)
        cls2 = Class(ClassName='MAT-01', CourseID=c2.CourseID, TeacherID=t1.UserID)
        db.session.add_all([cls1, cls2])
        db.session.commit()
        
        # Enroll Students
        db.session.add_all([
            Enrollment(ClassID=cls1.ClassID, StudentID=s1.UserID), 
            Enrollment(ClassID=cls2.ClassID, StudentID=s1.UserID)
        ])
        
        print("Database Phase 9 Enrollment Management Initialized!")

    app.run(debug=True)
