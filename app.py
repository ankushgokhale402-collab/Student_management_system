import re
import pandas as pd
import plotly.express as px
import streamlit as st
from database import init_db, add_student, get_students, get_student, update_student, delete_student, get_dashboard_stats

st.set_page_config(page_title='Student Management System', page_icon='🎓', layout='wide')
st.markdown('''<style>
.stApp{background:#f4f7fb} [data-testid="stSidebar"]{background:#102a43}
[data-testid="stSidebar"] *{color:white!important}
div[data-testid="stMetric"]{background:white;border:1px solid #e5edf5;padding:16px;border-radius:14px}
</style>''', unsafe_allow_html=True)

def valid_email(value):
    return bool(re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', value.strip()))

def dataframe():
    df = pd.DataFrame(get_students())
    if not df.empty:
        df['marks'] = pd.to_numeric(df['marks'])
        df['status'] = df['marks'].apply(lambda x: 'Pass' if x >= 40 else 'Fail')
    return df

try:
    init_db()
except Exception as exc:
    st.error('MySQL connection failed. Start MySQL Server and check your .env settings.')
    st.code(str(exc))
    st.stop()

st.sidebar.title('🎓 Student Portal')
page = st.sidebar.radio('Navigation', ['Dashboard', 'Add Student', 'View & Search', 'Update Student', 'Delete Student'])
st.title('🎓 Student Management System')
st.caption('Manage student records from one simple dashboard.')

if page == 'Dashboard':
    st.subheader('Dashboard Overview')
    stats = get_dashboard_stats()
    cols = st.columns(5)
    cols[0].metric('Total Students', stats['total_students'])
    for col, label, key in zip(cols[1:], ['Average Marks', 'Highest Marks', 'Lowest Marks', 'Total Courses'], ['average_marks','highest_marks','lowest_marks','total_courses']):
        val = stats[key]
        col.metric(label, f'{float(val):.2f}' if val is not None and key != 'total_courses' else (val if val is not None else '—'))
    df = dataframe()
    if df.empty:
        st.info('No student records yet. Add the first student to see dashboard analytics.')
    else:
        left, right = st.columns(2)
        course_counts = df.groupby('course', as_index=False).size().rename(columns={'size':'students'})
        left.plotly_chart(px.bar(course_counts, x='course', y='students', color='students', color_continuous_scale='Blues', title='Course-wise Student Distribution'), use_container_width=True)
        right.plotly_chart(px.histogram(df, x='marks', nbins=10, title='Marks Distribution', color_discrete_sequence=['#2563eb']), use_container_width=True)
        a, b = st.columns(2)
        status = df['status'].value_counts().rename_axis('status').reset_index(name='students')
        a.plotly_chart(px.pie(status, names='status', values='students', hole=.5, title='Pass / Fail Overview'), use_container_width=True)
        b.subheader('Latest Student Records')
        b.dataframe(df.tail(5).sort_values('student_id', ascending=False), use_container_width=True, hide_index=True)

elif page == 'Add Student':
    st.subheader('➕ Add New Student')
    with st.form('add_form', clear_on_submit=True):
        c1,c2 = st.columns(2)
        name = c1.text_input('Full Name *')
        age = c1.number_input('Age *', min_value=1, max_value=100, value=18)
        gender = c1.selectbox('Gender', ['Male','Female','Other'])
        course = c2.text_input('Course *')
        email = c2.text_input('Email *')
        marks = c2.number_input('Marks (0–100) *', min_value=0.0, max_value=100.0, step=.5)
        submit = st.form_submit_button('Save Student', type='primary', use_container_width=True)
    if submit:
        if not all([name.strip(), course.strip(), email.strip()]): st.warning('Please fill all required fields.')
        elif not valid_email(email): st.warning('Enter a valid email address.')
        else:
            try:
                add_student(name.strip(), int(age), gender, course.strip(), email.strip().lower(), float(marks))
                st.success('Student added successfully!'); st.rerun()
            except Exception as exc:
                if getattr(exc, 'errno', None) == 1062: st.error('This email is already registered.')
                else: st.error(f'Could not add student: {exc}')

elif page == 'View & Search':
    st.subheader('📋 Student Records')
    df = dataframe()
    if df.empty: st.info('No student records found.')
    else:
        c1,c2,c3 = st.columns([2,1,1])
        query = c1.text_input('Search by ID, name or email')
        courses = ['All Courses'] + sorted(df['course'].dropna().unique().tolist())
        course_filter = c2.selectbox('Course filter', courses)
        order = c3.selectbox('Sort marks', ['Default','Highest first','Lowest first'])
        if query:
            q = query.strip().lower()
            df = df[df['student_id'].astype(str).str.contains(q) | df['full_name'].str.lower().str.contains(q, na=False) | df['email'].str.lower().str.contains(q, na=False)]
        if course_filter != 'All Courses': df = df[df['course'] == course_filter]
        if order != 'Default': df = df.sort_values('marks', ascending=(order == 'Lowest first'))
        st.caption(f'{len(df)} matching student(s)')
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.download_button('⬇️ Export CSV', df.to_csv(index=False).encode('utf-8-sig'), 'student_records.csv', 'text/csv')
        if st.button('🔄 Refresh'): st.rerun()

elif page == 'Update Student':
    st.subheader('✏️ Update Student')
    students = get_students()
    if not students: st.info('No students available to update.')
    else:
        options = {f"{s['student_id']} — {s['full_name']} ({s['email']})": s['student_id'] for s in students}
        selected = st.selectbox('Select student', list(options))
        student = get_student(options[selected])
        with st.form('update_form'):
            c1,c2 = st.columns(2)
            name = c1.text_input('Full Name', student['full_name'])
            age = c1.number_input('Age', min_value=1, max_value=100, value=int(student['age']))
            genders = ['Male','Female','Other']; current = student['gender'] if student['gender'] in genders else 'Other'
            gender = c1.selectbox('Gender', genders, index=genders.index(current))
            course = c2.text_input('Course', student['course'])
            email = c2.text_input('Email', student['email'])
            marks = c2.number_input('Marks (0–100)', min_value=0.0, max_value=100.0, value=float(student['marks']), step=.5)
            save = st.form_submit_button('Update Student', type='primary', use_container_width=True)
        if save:
            if not all([name.strip(), course.strip(), email.strip()]): st.warning('Name, course and email are required.')
            elif not valid_email(email): st.warning('Enter a valid email address.')
            else:
                try:
                    update_student(student['student_id'], name.strip(), int(age), gender, course.strip(), email.strip().lower(), float(marks))
                    st.success('Student updated successfully!'); st.rerun()
                except Exception as exc:
                    if getattr(exc, 'errno', None) == 1062: st.error('Another student already uses this email.')
                    else: st.error(f'Could not update student: {exc}')

elif page == 'Delete Student':
    st.subheader('🗑️ Delete Student')
    students = get_students()
    if not students: st.info('No students available to delete.')
    else:
        options = {f"{s['student_id']} — {s['full_name']} ({s['email']})": s['student_id'] for s in students}
        selected = st.selectbox('Select student', list(options))
        student = get_student(options[selected])
        st.warning('Review this record. Deletion cannot be undone.')
        st.dataframe(pd.DataFrame([student]), use_container_width=True, hide_index=True)
        confirm = st.checkbox('I confirm that I want to permanently delete this record.')
        if st.button('Delete Student Permanently', type='primary', disabled=not confirm):
            try:
                delete_student(student['student_id']); st.success('Student deleted.'); st.rerun()
            except Exception as exc: st.error(f'Could not delete student: {exc}')
