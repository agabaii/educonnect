import bcrypt
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_migrate import Migrate
import os
from werkzeug.utils import secure_filename
from datetime import datetime




app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:0205@localhost/bot_registration'
app.config['SECRET_KEY'] = 'supersecretkey'

db = SQLAlchemy(app)
migrate = Migrate(app, db)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(50), nullable=False)
    login = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    group_number = db.Column(db.String(50), nullable=True)

    courses = db.relationship('CourseEnrollment', back_populates='student', overlaps="student")

    
    def check_password(self, password):
        return bcrypt.checkpw(password.encode('utf-8'), self.password.encode('utf-8'))
    


class CourseEnrollment(db.Model):
    __tablename__ = 'course_enrollments'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    student_name = db.Column(db.String(100), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)

    student = db.relationship('User', back_populates='courses', overlaps="enrolled_student")
    course = db.relationship('Course', back_populates='enrollments', overlaps="enrolled_course")

    def __repr__(self):
        return f"<Enrollment {self.student.username} - {self.course.title}>"


class Course(db.Model):
    __tablename__ = 'courses'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    lessons = db.Column(db.Integer, nullable=False)
    link = db.Column(db.String(255), nullable=False)

    enrollments = db.relationship('CourseEnrollment', back_populates='course', overlaps="course")


class Group(db.Model):
    __tablename__ = 'group'

    id = db.Column(db.Integer, primary_key=True)
    group_number = db.Column(db.String(50), nullable=False)
    profession = db.Column(db.String(100), nullable=False)


class Schedule(db.Model):
    __tablename__ = 'schedule'
    schedule_id = db.Column(db.Integer, primary_key=True)
    group_number = db.Column(db.String(50), nullable=False)
    weekday = db.Column(db.String(15), nullable=False)
    pair_number = db.Column(db.Integer, nullable=False)
    class_time = db.Column(db.String(15), nullable=False)
    subject_name = db.Column(db.String(255), nullable=False)
    classroom_name = db.Column(db.String(50), nullable=False)


class PM01Schedule(db.Model):
    __tablename__ = 'pm01_schedule'

    id = db.Column(db.Integer, primary_key=True)
    day = db.Column(db.String(10), nullable=False)
    time_slot = db.Column(db.String(20), nullable=False)
    location = db.Column(db.String(10), nullable=True)
    def __repr__(self):
        return f"<PM01Schedule {self.day} {self.time_slot} {self.location}>"


class PM02Schedule(db.Model):
    __tablename__ = 'pm02_schedule'

    id = db.Column(db.Integer, primary_key=True)
    day = db.Column(db.String(10), nullable=False)
    time_slot = db.Column(db.String(20), nullable=False)
    location = db.Column(db.String(10), nullable=True)
    def __repr__(self):
        return f"<PM02Schedule {self.day} {self.time_slot} {self.location}>"




class Grade(db.Model):
    __tablename__ = 'grades'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    subject_name = db.Column(db.String(100), nullable=False)
    grade = db.Column(db.String(10), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    date = db.Column(db.Date, nullable=False)

class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    message = db.Column(db.String(255), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='notifications', lazy=True)
    def __repr__(self):
        return f"<Notification {self.message}>"

class Statement(db.Model):
    __tablename__ = 'statements'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    type = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(50), default='На рассмотрении')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Replacement(db.Model):
    __tablename__ = 'replacements'
    id = db.Column(db.Integer, primary_key=True)
    old_subject = db.Column(db.String(100), nullable=False)
    new_subject = db.Column(db.String(100), nullable=False)
    replaced_by = db.Column(db.String(100), nullable=False)
    date = db.Column(db.Date, nullable=False)

class Exam(db.Model):
    __tablename__ = 'exams'
    id = db.Column(db.Integer, primary_key=True)
    subject_name = db.Column(db.String(100), nullable=False)
    group_number = db.Column(db.String(50), nullable=False)
    date = db.Column(db.Date, nullable=False)
    time = db.Column(db.Time, nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

class Assignment(db.Model):
    __tablename__ = 'assignments'
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    subject_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    file_url = db.Column(db.String(255), nullable=True)
    
class Material(db.Model):
    __tablename__ = 'materials'
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    subject_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    file_url = db.Column(db.String(255), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)


class Attendance(db.Model):
    __tablename__ = 'attendance'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    subject_name = db.Column(db.String(100), nullable=False)
    date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(50), nullable=False)  # Пример: "Присутствует" или "Отсутствует"

    student = db.relationship('User', backref='attendance', lazy=True)










UPLOAD_FOLDER = './uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

#переходы и функциональности

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/about')
def about():
    return render_template('about.html')

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login = request.form['login']
        password = request.form['password']

        user = User.query.filter_by(login=login).first()

        if user and user.check_password(password):
            login_user(user)

            print(f"Текущий пользователь: {user.username}, Роль: {user.role}")

            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            else:
                if user.role == 'студент':
                    return redirect(url_for('student_dashboard'))
                elif user.role == 'преподаватель':
                    return redirect(url_for('teacher_dashboard'))
                elif user.role == 'администрация':
                    return redirect(url_for('admin_dashboard'))
                else:
                    return "Роль пользователя не распознана", 403
        else:
            flash('Неверный логин или пароль', 'danger')
            return redirect(url_for('login'))

    return render_template('login.html')


@app.route('/student/dashboard')
@login_required
def student_dashboard():
    if current_user.role != 'студент':
        return "Нет доступа", 403

    student_courses = CourseEnrollment.query.filter_by(student_id=current_user.id).all()
    return render_template('student_dashboard.html', student_courses=student_courses)


@app.route('/student/profile')
@login_required
def student_profile():
    if current_user.role != 'студент':
        return "Нет доступа", 403

    student_courses = CourseEnrollment.query.filter_by(student_id=current_user.id).all()
    return render_template('student_profile.html', student=current_user, student_courses=student_courses)


@app.route('/courses')
@login_required
def view_courses():
    if current_user.role != 'студент':
        return "Нет доступа", 403

    available_courses = Course.query.all()
    return render_template('courses.html', available_courses=available_courses)

def add_courses():
    courses = [
        {"title": "Курс по Python от edX", "description": "Изучите основы Python с этим бесплатным курсом на платформе edX.", "lessons": 10, "link": "https://www.edx.org/course/introduction-to-python"},
        {"title": "Основы HTML и CSS от Coursera", "description": "Этот курс от Coursera научит вас основам веб-разработки.", "lessons": 8, "link": "https://www.coursera.org/learn/HTML-CSS"},
        {"title": "Введение в машинное обучение от Udacity", "description": "Курс для начинающих, чтобы понять основы машинного обучения.", "lessons": 12, "link": "https://www.udacity.com/course/intro-to-machine-learning--ud120"},
        {"title": "Основы JavaScript от freeCodeCamp", "description": "Освойте JavaScript с нуля с этим бесплатным курсом от freeCodeCamp.", "lessons": 14, "link": "https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures/"},
        {"title": "Веб-разработка для начинающих от Udemy", "description": "Введение в веб-разработку, идеальный курс для начинающих.", "lessons": 16, "link": "https://www.udemy.com/course/web-development-for-beginners/"}
    ]

    for course in courses:
        existing_course = Course.query.filter_by(title=course['title']).first()
        if not existing_course:
            new_course = Course(
                title=course['title'],
                description=course['description'],
                lessons=course['lessons'],
                link=course['link']
            )
            db.session.add(new_course)
    
    db.session.commit()

@app.before_request
def initialize_courses():
    with app.app_context():
        add_courses()


@app.route('/enroll-course', methods=['POST'])
@login_required
def enroll_course():
    if current_user.role != 'студент':
        return "Нет доступа", 403

    course_id = request.form.get('course_id')
    course = Course.query.get(course_id)

    if not course:
        flash('Курс не найден', 'danger')
        return redirect(url_for('view_courses'))

    existing_enrollment = CourseEnrollment.query.filter_by(student_id=current_user.id, course_id=course.id).first()
    if existing_enrollment:
        flash('Вы уже записаны на этот курс', 'info')
        return redirect(url_for('view_courses'))

    enrollment = CourseEnrollment(
        student_id=current_user.id, 
        student_name=current_user.username,
        course_id=course.id
    )
    db.session.add(enrollment)
    db.session.commit()

    flash(f'Вы успешно записаны на курс: {course.title}', 'success')
    
    return redirect(url_for('confirmation_page', course_id=course.id))


@app.route('/student/notifications', methods=['GET'])
@login_required
def student_notifications():
    if current_user.role != 'студент':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    notifications = Notification.query.filter_by(user_id=current_user.id).all()  # Получаем уведомления для студента
    return render_template('student_notifications.html', notifications=notifications)




@app.route('/confirmation/<int:course_id>', methods=['GET'])
@login_required
def confirmation_page(course_id):
    course = Course.query.get(course_id)
    if not course:
        flash('Курс не найден', 'danger')
        return redirect(url_for('view_courses'))

    enrollment = CourseEnrollment.query.filter_by(student_id=current_user.id, course_id=course_id).first()

    return render_template('confirmation.html', course=course, enrollment=enrollment)



@app.route('/student/schedule')
@login_required
def student_schedule():
    """Отображение расписания для студентов по их группе."""
    if current_user.role != 'студент':
        flash('Доступ запрещен', 'danger')
        return redirect(url_for('dashboard'))

    schedule = Schedule.query.filter_by(group_number=current_user.group_number).all()
    return render_template('student_schedule.html', schedule=schedule)


@app.route('/student/materials')
@login_required
def student_materials():
    if current_user.role != 'студент':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    materials = Material.query.all()
    return render_template('student_materials.html', materials=materials)

@app.route('/student/attendance')
@login_required
def student_attendance():
    """Просмотр долгов по посещаемости студентом."""
    if current_user.role != 'студент':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    attendance_records = Attendance.query.filter_by(student_id=current_user.id, status='Отсутствует').all()
    return render_template('student_attendance.html', attendance_records=attendance_records)










@app.route('/teacher/dashboard')
@login_required
def teacher_dashboard():
    if current_user.role != 'преподаватель':
        return "Нет доступа", 403
    return render_template('teacher_dashboard.html')






@app.route('/teacher/schedule', methods=['GET', 'POST'])
@login_required
def teacher_schedule():
    if current_user.role != 'преподаватель':
        flash('Доступ запрещен', 'danger')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        subject = request.form.get('subject')  # Получаем выбранный предмет
        print(f"Выбран предмет: {subject}")  # Для отладки

        # В зависимости от выбранного предмета, выбираем соответствующее расписание
        if subject == 'PM01':
            schedule = PM01Schedule.query.all()  # Запрашиваем расписание для PM01
        elif subject == 'PM02':
            schedule = PM02Schedule.query.all()  # Запрашиваем расписание для PM02
        else:
            flash('Неверный выбор предмета', 'danger')
            return redirect(url_for('teacher_schedule'))

        print(f"Расписание: {schedule}")  # Для отладки
        return render_template('teacher_schedule.html', subject=subject, schedule=schedule)

    return render_template('select_subject.html')  # Переход к выбору предмета







@app.route('/statements', methods=['GET', 'POST'])
@login_required
def statements():
    if request.method == 'POST':
        statement_type = request.form.get('type')
        description = request.form.get('description')

        new_statement = Statement(
            user_id=current_user.id,
            type=statement_type,
            description=description
        )
        db.session.add(new_statement)
        db.session.commit()

        flash("Ваше заявление отправлено.", "success")
        return redirect(url_for('statements'))

    user_statements = Statement.query.filter_by(user_id=current_user.id).all()
    return render_template('statements.html', statements=user_statements)



@app.route('/teacher/notifications', methods=['GET'])
@login_required
def teacher_notifications():
    if current_user.role != 'преподаватель':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    notifications = Notification.query.filter_by(user_id=current_user.id).all()  # Получаем уведомления для преподавателя
    return render_template('teacher_notifications.html', notifications=notifications)



@app.route('/teacher/journal', methods=['GET', 'POST'])
@login_required
def teacher_journal():
    """Журнал для преподавателей."""
    if current_user.role != 'преподаватель':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        student_id = request.form.get('student_id')
        subject_name = request.form.get('subject_name')
        grade = request.form.get('grade')
        grade_type = request.form.get('type')

        new_grade = Grade(
            student_id=student_id,
            subject_name=subject_name,
            grade=grade,
            type=grade_type,
            date=datetime.now()
        )
        db.session.add(new_grade)
        db.session.commit()

        notification = Notification(
            user_id=student_id,
            message=f"Вам выставлена оценка по предмету {subject_name}: {grade}",
            type="оценка"
        )
        db.session.add(notification)
        db.session.commit()

        flash("Оценка успешно добавлена и студент уведомлен.", "success")
        return redirect(url_for('teacher_journal'))

    students = User.query.filter_by(role='студент').all()
    return render_template('teacher_journal.html', students=students)

@app.route('/teacher/assignments', methods=['GET', 'POST'])
@login_required
def teacher_assignments():
    """Управление заданиями преподавателей."""
    if current_user.role != 'преподаватель':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        subject_name = request.form.get('subject_name')
        description = request.form.get('description')
        due_date = request.form.get('due_date')

        new_assignment = Assignment(
            teacher_id=current_user.id,
            subject_name=subject_name,
            description=description,
            due_date=datetime.strptime(due_date, '%Y-%m-%d')
        )
        db.session.add(new_assignment)
        db.session.commit()

        students = User.query.filter_by(role='студент').all()
        for student in students:
            notification = Notification(
                user_id=student.id,
                message=f"Новое задание по предмету {subject_name}: {description}",
                type="задание"
            )
            db.session.add(notification)

        db.session.commit()
        flash("Задание успешно добавлено и студенты уведомлены.", "success")
        return redirect(url_for('teacher_assignments'))

    assignments = Assignment.query.filter_by(teacher_id=current_user.id).all()
    return render_template('teacher_assignments.html', assignments=assignments)

@app.route('/teacher/exams', methods=['GET', 'POST'])
@login_required
def teacher_exams():
    """Управление экзаменами преподавателей."""
    if current_user.role != 'преподаватель':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        subject_name = request.form.get('subject_name')
        group_number = request.form.get('group_number')
        date = request.form.get('date')
        time = request.form.get('time')

        new_exam = Exam(
            subject_name=subject_name,
            group_number=group_number,
            date=datetime.strptime(date, '%Y-%m-%d'),
            time=datetime.strptime(time, '%H:%M').time(),
            teacher_id=current_user.id
        )
        db.session.add(new_exam)
        db.session.commit()

        students = User.query.filter_by(group_number=group_number, role='студент').all()
        for student in students:
            notification = Notification(
                user_id=student.id,
                message=f"Назначен экзамен по предмету {subject_name} на {date} в {time}",
                type="экзамен"
            )
            db.session.add(notification)

        db.session.commit()
        flash("Экзамен успешно добавлен и студенты уведомлены.", "success")
        return redirect(url_for('teacher_exams'))

    exams = Exam.query.filter_by(teacher_id=current_user.id).all()
    return render_template('teacher_exams.html', exams=exams)


@app.route('/teacher/materials', methods=['GET', 'POST'])
@login_required
def teacher_materials():
    if current_user.role != 'преподаватель':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        subject_name = request.form.get('subject_name')
        description = request.form.get('description')
        file = request.files['file']

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)

            new_material = Material(
                teacher_id=current_user.id,
                subject_name=subject_name,
                description=description,
                file_url=filename
            )
            db.session.add(new_material)
            db.session.commit()
            flash("Материал успешно загружен.", "success")
            return redirect(url_for('teacher_materials'))

        flash("Недопустимый формат файла.", "danger")

    materials = Material.query.filter_by(teacher_id=current_user.id).all()
    return render_template('teacher_materials.html', materials=materials)

ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif'}
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/teacher/attendance', methods=['GET', 'POST'])
@login_required
def teacher_attendance():
    if current_user.role != 'преподаватель':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        student_id = request.form.get('student_id')
        subject_name = request.form.get('subject_name')
        status = request.form.get('status')

        new_attendance = Attendance(
            student_id=student_id,
            subject_name=subject_name,
            date=datetime.now(),
            status=status
        )
        db.session.add(new_attendance)
        db.session.commit()
        flash("Посещаемость обновлена.", "success")
        return redirect(url_for('teacher_attendance'))

    students = User.query.filter_by(role='студент').all()
    return render_template('teacher_attendance.html', students=students)










def send_notification(user_id, message):
    notification = Notification(
        user_id=user_id,
        message=message
    )
    db.session.add(notification)
    db.session.commit()
















@app.route('/admin_dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'администрация':
        return "Нет доступа", 403
    return render_template('admin_dashboard.html')



@app.route('/admin/add_user', methods=['GET', 'POST'])
@login_required
def admin_add_user():
    flash("Функционал добавления пользователей пока не реализован.", "info")
    return redirect(url_for('admin_users'))



@app.route('/admin/add_schedule', methods=['GET', 'POST'])
def admin_add_schedule():
    flash("Функционал добавления пользователей пока не реализован.", "info")
    return redirect(url_for('admin_schedule'))




    

@app.route('/admin/replacements', methods=['GET', 'POST'])
@login_required
def admin_replacements():
    if current_user.role != 'администрация':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        old_subject = request.form.get('old_subject')
        new_subject = request.form.get('new_subject')
        replaced_by = current_user.username

        new_replacement = Replacement(
            old_subject=old_subject,
            new_subject=new_subject,
            replaced_by=replaced_by,
            date=datetime.now()
        )
        db.session.add(new_replacement)
        db.session.commit()

        students = User.query.filter_by(role='студент').all()
        for student in students:
            notification = Notification(
                user_id=student.id,
                message=f"Замена предмета: {old_subject} на {new_subject}",
                type="замена"
            )
            db.session.add(notification)

        db.session.commit()
        flash("Замена предмета успешно добавлена и уведомления разосланы.", "success")
        return redirect(url_for('admin_replacements'))

    return render_template('admin_replacements.html')

@app.route('/admin/statements', methods=['GET', 'POST'])
@login_required
def admin_statements():
    if current_user.role != 'администрация':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        statement_id = request.form['statement_id']
        action = request.form['action']

        statement = Statement.query.get(statement_id)
        if action == 'approve':
            statement.status = 'Одобрено'
        elif action == 'reject':
            statement.status = 'Отклонено'
        
        db.session.commit()
        flash(f"Заявление {statement.id} было {statement.status.lower()}", "success")

    statements = Statement.query.all()
    return render_template('admin_statements.html', statements=statements)



@app.route('/admin/users', methods=['GET', 'POST'])
@login_required
def admin_users():
    if current_user.role != 'администрация':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        role = request.form.get('role')
        login = request.form.get('login')
        password = request.form.get('password')
        email = request.form.get('email')

        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        new_user = User(
            username=username,
            role=role,
            login=login,
            password=hashed_password,
            email=email
        )
        db.session.add(new_user)
        db.session.commit()

        flash(f"Пользователь {username} успешно добавлен.", "success")
        return redirect(url_for('admin_users'))

    users = User.query.all()
    return render_template('admin_users.html', users=users)


@app.route('/admin/user/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
def admin_edit_user(user_id):
    if current_user.role != 'администрация':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    user = User.query.get(user_id)
    if request.method == 'POST':
        user.username = request.form.get('username')
        user.role = request.form.get('role')
        user.login = request.form.get('login')
        user.password = request.form.get('chek_password')
        user.email = request.form.get('email')
        db.session.commit()
        flash(f"Пользователь {user.username} успешно обновлен.", "success")
        return redirect(url_for('admin_users'))

    return render_template('admin_edit_user.html', user=user)

@app.route('/admin/schedule')
@login_required
def admin_schedule():
    if current_user.role != 'администрация':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    schedule = Schedule.query.all()
    return render_template('admin_schedule.html', schedule=schedule)


@app.route('/admin/notifications', methods=['GET', 'POST'])
@login_required
def admin_notifications():
    if current_user.role != 'администрация':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        message = request.form.get('message')
        user_id = request.form.get('user_id')

        if user_id == 'all':
            users = User.query.all()
            for user in users:
                notification = Notification(
                    user_id=user.id,
                    message=message,
                    type="общие"
                )
                db.session.add(notification)
        else:
            notification = Notification(
                user_id=user_id,
                message=message,
                type="личные"
            )
            db.session.add(notification)

        db.session.commit()
        flash("Уведомление успешно отправлено.", "success")
        return redirect(url_for('admin_notifications'))

    users = User.query.all()
    return render_template('admin_notifications.html', users=users)

@app.route('/admin/schedule/edit/<int:schedule_id>', methods=['GET', 'POST'])
@login_required
def admin_edit_schedule(schedule_id):
    if current_user.role != 'администрация':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    schedule = Schedule.query.get(schedule_id)
    if request.method == 'POST':
        schedule.weekday = request.form.get('weekday')
        schedule.class_time = request.form.get('class_time')
        schedule.subject_name = request.form.get('subject_name')
        schedule.teacher_name = request.form.get('teacher_name')
        schedule.classroom_name = request.form.get('classroom_name')
        db.session.commit()
        flash("Расписание обновлено.", "success")
        return redirect(url_for('admin_schedule'))

    return render_template('admin_edit_schedule.html', schedule=schedule)


@app.route('/admin/delete_user/<int:user_id>', methods=['POST'])
@login_required
def admin_delete_user(user_id):
    if current_user.role != 'администрация':
        flash("Доступ запрещен", "danger")
        return redirect(url_for('dashboard'))

    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash(f"Пользователь {user.username} удален.", "success")
    return redirect(url_for('admin_users'))












@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
