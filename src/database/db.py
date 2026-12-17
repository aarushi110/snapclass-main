from src.database.config import supabase
import bcrypt


def hash_pass(pwd):
   return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()


def check_pass(pwd, hashed):
   return bcrypt.checkpw(pwd.encode(), hashed.encode())

   
def check_teacher_exists(username):
#Checks for unique username, returns false when username is already taken
   response = supabase.table("teachers").select("username").eq("username",username).execute()
   return len(response.data) > 0


def create_teacher(username,password,name):

   data = {  "username" : username, "password" : hash_pass(password), "name": name }
   response = supabase.table("teachers").insert(data).execute()
   return response.data


def teacher_login(username, password):
   response = supabase.table("teachers").select("*").eq("username", username).execute()
   if response.data:
      teacher = response.data[0]
      if check_pass(password, teacher['password']):
         return teacher
   return None


def get_all_students():
   response = supabase.table('students').select("*").execute()
   return response.data


def create_student(new_name, face_embedding=None, voice_embedding=None):
   data = {'name':new_name, 'face_embedding':face_embedding, 'voice_embedding':voice_embedding}
   response = supabase.table('students').insert(data).execute()
   return response.data


def create_subject(subject_code, name, section, teacher_id):
   data = {"subject_code":subject_code, "name":name, "section":section, "teacher_id":teacher_id}
   response = supabase.table("subjects").insert(data).execute()
   return response.data


def get_teacher_subjects(teacher_id):
   response = supabase.table('subjects').select("*, subject_students(count), attendance_logs(timestamp)").eq("teacher_id", teacher_id).execute()
   subjects = response.data


   for sub in subjects:
      sub['total_students'] = sub.get("subject_students", [{}])[0].get('count', 0) if sub.get('subject_students') else 0
      attendance = sub.get('attendance_logs', [])
      unique_sessions = len(set(log['timestamp'] for log in attendance))
      sub['total_classes'] = unique_sessions

      sub.pop('subject_student', None)
      sub.pop('attendance_logs', None)

   return subjects


def enroll_student_to_subject(student_id, subject_id):
   data = {'student_id': student_id, 'subject_id': subject_id}
   response = supabase.table('subject_students').insert(data).execute()
   return response.data


def unenroll_student_to_subject(student_id, subject_id):
   response = supabase.table('subject_students').delete().eq('student_id', student_id).eq('subject_id', subject_id).execute()
   return response.data


def get_student_subjects(student_id):
   response = supabase.table('subject_students').select('*, subjects(*)').eq('student_id', student_id).execute()
   return response.data


def get_student_attendance(student_id):
   response = supabase.table('attendance_logs').select('*, subjects(*)').eq('student_id', student_id).execute()
   return response.data

def create_attendance(logs):
   response = supabase.table('attendance_logs').insert(logs).execute()
   return response.data

def get_attendance_for_teacher(teacher_id):
   response = supabase.table('attendance_logs').select("*, subjects!inner(*)").eq('subjects.teacher_id', teacher_id).execute()
   return response.data



   





#GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO anon, authenticated;
#GRANT USAGE, SELECT, UPDATE ON ALL SEQUENCES IN SCHEMA public TO anon, authenticated; 
#postgrest.exceptions.APIError: {'message': 'permission denied for table teachers', 'code': '42501', 'hint': 'Grant the required privileges to the current role with: GRANT SELECT ON public.teachers TO anon;', 'details': None}
# Traceback:
# File "C:\Users\YASH\Desktop\snapclass\app.py", line 22, in <module>
#     main()
#     ~~~~^^
# File "C:\Users\YASH\Desktop\snapclass\app.py", line 14, in main
#     teacher_screen()
#     ~~~~~~~~~~~~~~^^
# File "C:\Users\YASH\Desktop\snapclass\src\screens\teacher_screen.py", line 15, in teacher_screen
#     teacher_screen_register()
#     ~~~~~~~~~~~~~~~~~~~~~~~^^
# File "C:\Users\YASH\Desktop\snapclass\src\screens\teacher_screen.py", line 102, in teacher_screen_register
#     success, message = register_teacher(teacher_username, teacher_name, teacher_pass, teacher_pass_confirm)
#                        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
# File "C:\Users\YASH\Desktop\snapclass\src\screens\teacher_screen.py", line 57, in register_teacher
#     if check_teacher_exists(teacher_username):
#        ~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^
# File "C:\Users\YASH\Desktop\snapclass\src\database\db.py", line 15, in check_teacher_exists
#     response = supabase.table("teachers").select("username").eq("username",username).execute()
# File "C:\Users\YASH\Desktop\snapclass\venv\Lib\site-packages\postgrest\_sync\request_builder.py", line 109, in execute
#     raise APIError(dict(json_obj))




