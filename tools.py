from langchain_core.tools import tool
from database_connection import connection
import json

@tool
def create_students_table()->str:
    '''Create a students table in the database to store student information.'''
    try:
        (con,cursor) = connection()
        cursor.execute("""
            create table students(
                student_id integer primary key autoincrement,
                name text not null,
                address text not null,
                email text unique not null
            )
        """)
        con.commit()
        cursor.close()
        con.close()
        return "Student Table Created Successfully"
    except Exception as e:
        return f"Error: {e}"

@tool
def create_courses_table()->str:
    '''Create a courses table in the database to store student information.'''
    try:
        (con,cursor) = connection()
        cursor.execute("""
            create table courses(
                course_id integer primary key autoincrement,
                course_name text not null unique,
                course_fees integer not null,
                duration text not null
            )
        """)
        con.commit()
        cursor.close()
        con.close()
        return "Course Table Created Successfully"
    except Exception as e:
        return f"Error: {e}"

@tool
def create_enrollments_table()->str:
    '''Create an enrollments table to manage student course enrollments.'''
    try:
        (con,cursor) = connection()
        cursor.execute("""
            create table enrollments(
                enrollment_id integer primary key autoincrement,
                enroll_date default current_timestamp,
                course_id integer,
                student_id integer,
                foreign key(course_id) references courses(course_id)
                foreign key(student_id) references students(student_id)
            )
        """)
        con.commit()
        cursor.close()
        con.close()
        return "Enrollment Table Created Successfully"
    except Exception as e:
        return f"Error: {e}"

# @tool 
# def add_student_details(name:str,address:str,email:str)->str:
#     """Insert a new student into the students table."""
#     try:
#         (con,cursor) = connection()
#         cursor.execute("""
#             insert into students(name,address,email) values(?,?,?)
#         """,(name,address,email))
#         con.commit()
#         student_id = cursor.lastrowid
#         cursor.close()
#         con.close()
#         return student_id
#     except Exception as e:
#         return f"Error: {e}"

# @tool 
# def add_course_details(course_name:str,course_fees:str,duration:str)->str:
#     """Insert a new course into the courses table."""
#     try:
#         (con,cursor) = connection()
#         cursor.execute("""
#             insert into courses(course_name,course_fees,duration) values(?,?,?)
#         """,(course_name,course_fees,duration))
#         con.commit()
#         course_id = cursor.lastrowid
#         cursor.close()
#         con.close()
#         return course_id
#     except Exception as e:
#         return f"Error: {e}"

# @tool 
# def add_enrollment_details(course_id:int,student_id:int)->str:
#     """ Enroll an existing student in an existing course."""
#     try:
#         (con,cursor) = connection()
#         cursor.execute("""
#             insert into enrollments(course_id,student_id) values(?,?)
#         """,(course_id,student_id))
#         con.commit()
#         row = cursor.rowcount
#         cursor.close()
#         con.close()
#         if row == 1:
#             return f"Data inserted Successfully"
#         else:
#             return f"Data inserted failed"
#     except Exception as e:
#         return f"Error: {e}"

@tool 
def add_details(name:str,address:str,email:str,course_name:str,course_fees:str,duration:str)->str:
    """Register a student and enroll the student in a course."""
    try:
        (con,cursor) = connection()

        
        #insert students...................
        cursor.execute('''
            select * from students where email = ?
        ''',(email,))
        exist_user = cursor.fetchone()
        
        if exist_user:
            return "User details already exist in our database."
        else:
            cursor.execute('''
                insert into students(name,address,email) values(?,?,?)
            ''',(name,address,email))
            student_id = cursor.lastrowid
        

        
        #insert course........................
        cursor.execute('''
                select * from courses where course_name = ?
        ''',(course_name,))
        exist_course = cursor.fetchone()
       
        if exist_course:
            # return "Course details already exist in our database."
             course_id =exist_course[0]
        else:
            cursor.execute('''
                insert into courses(course_name,course_fees,duration) values(?,?,?)
            ''',(course_name,course_fees,duration))
            course_id = cursor.lastrowid

        
        #insert enrollments..........................
        cursor.execute('''
            select * from enrollments where student_id = ? and course_id = ?
        ''',(student_id,course_id))
        exist_course = cursor.fetchone()
        if exist_course:
            con.rollback()
            return "Student already enrolled in this course"
        else:
            cursor.execute('''
                insert into enrollments(student_id,course_id) values(?,?)
            ''',(student_id,course_id))
        
        con.commit()
        return "Student and course enrollment completed successfully."
    except Exception as e:
        con.rollback()
        return f"error: {e}"
    finally:
        cursor.close()
        con.close()

@tool
def get_details()->str:
    """Retrieve all student details along with their course
    and enrollment information from the database."""
    try:
        (con,cursor) = connection()
        cursor.execute('''
            select students.name, students.email , students.address, courses.course_name, courses.course_fees, courses.duration,
            enrollments.enrollment_id,enrollments.enroll_date from enrollments
            inner join students
            inner join courses
            on enrollments.student_id = students.student_id
            and enrollments.course_id = courses.course_id
        ''')
        getDetails = cursor.fetchall()
        data = []
        for i in getDetails:
            data.append({
                "Student Name": i[0],
                "Student Email": i[1],
                "Student Address": i[2],
                "Course Name": i[3],
                "Course Fees": i[4],
                "Course Duration": i[5],
                "Enrollment Id": i[6],
                "Enrollment Date": i[7]
            })
        return json.dumps(data,indent=1)
    except Exception as e:
        return f"Error: {e}"
    finally:
        cursor.close()
        con.close()

@tool
def get_detail_by_id(studentId:int)->str:
    """Retrieve a specific student's details along with their
    course and enrollment information using the student ID."""
    try:
        (con,cursor) = connection()
        cursor.execute('''
            select students.name, students.email, students.address, courses.course_name, courses.course_fees, courses.duration,
            enrollments.enrollment_id,enrollments.enroll_date from enrollments
            inner join students
            inner join courses
            on enrollments.student_id = students.student_id
            and enrollments.course_id = courses.course_id
            where students.student_id = ?
        ''',(studentId,))
        getDetail = cursor.fetchone()
        data = []
        data.append({
            "Student Name": getDetail[0],
            "Student Email": getDetail[1],
            "Student Address": getDetail[2],
            "Course Name": getDetail[3],
            "Course Fees": getDetail[4],
            "Course Duration": getDetail[5],
            "Enrollment Id": getDetail[6],
            "Enrollment Date": getDetail[7]
        })
        return json.dumps(data,indent=1)
    except Exception as e:
        return f"Error: {e}"
    finally:
        cursor.close()
        con.close()

@tool
def update_details(name:str,address:str,course_name:str,student_id:str)->str:
    """Update an existing student's name, address, and course
    enrollment using the student ID. Retain existing student
    information if new values are not provided."""
    try:
        (con,cursor) = connection()
        cursor.execute('''
            select * from students where student_id = ?
        ''',(student_id,))
        getStudentDetails = cursor.fetchone()
        if getStudentDetails:
            name = name or getStudentDetails[1]
            address = address or getStudentDetails[2]
            cursor.execute('''
                update students set name= ?, address= ? where student_id = ?
            ''',(name,address,student_id))
        else:
            return "No student found"
        
        cursor.execute('''
            select * from courses where course_name = ?
        ''',(course_name,))
        getCourseDetail = cursor.fetchone()
        courseId = getCourseDetail[0]
        if getCourseDetail: 
            cursor.execute('''
                update enrollments set course_id = ? where student_id = ?
            ''',(courseId,student_id))
        else:
            con.rollback()
            return "No Course Found"
        con.commit()
        return "Student and course enrollment updated successfully."

    except Exception as e:
        con.rollback()
        return f"Error: {e}"
    finally:
        cursor.close()
        con.close()

@tool
def delete_details(student_id:int)->str:
    """Delete an existing student and all associated enrollment
        records using the student ID.
        Roll back all changes if any deletion operation fails."""
    try:
        (con,cursor) = connection()
        cursor.execute('''
            select * from enrollments where student_id = ?
        ''',(student_id,))
        getUser = cursor.fetchone()
        if getUser:
            cursor.execute('''
                delete from enrollments where student_id = ?
            ''',(student_id,))
            row = cursor.rowcount
            if row == 1:
                cursor.execute('''
                    delete from students where student_id = ?
                ''',(student_id,))
                con.commit()
                return "Student Deleted Successfully"
            else:
                con.rollback()
                return "Delete Failed"

        else:
            con.rollback()
            return "User Not found"
        
    except Exception as e:
        return f"Error: {e}"
    finally:
        cursor.close()
        con.close()

