import json
import os
import time
from datetime import date, datetime
import pandas as pd
import streamlit as st

# --- ตั้งค่าหน้าเว็บ ---
st.set_page_config(
    page_title="Smart Study Planner",
    page_icon="📚",
    layout="wide"
)

DATA_FILE = "study_planner_data.json"

SUBJECT_OPTIONS = [
    "คณิตศาสตร์",
    "วิทยาศาสตร์",
    "ภาษาไทย",
    "ภาษาอังกฤษ",
    "สังคมศึกษา",
    "คอมพิวเตอร์",
    "สุขศึกษาและพลศึกษา",
    "ศิลปะ",
    "การงานอาชีพ",
    "อื่นๆ",
]


# --- ส่วนจัดการข้อมูลด้วย Python ล้วน (JSON) ---
def get_default_data():
    return {
        "next_task_id": 1,
        "next_exam_id": 1,
        "tasks": [],
        "exams": [],
    }


def load_data():
    if not os.path.exists(DATA_FILE):
        data = get_default_data()
        save_data(data)
        return data
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        data = get_default_data()
        save_data(data)
        return data

    default_data = get_default_data()
    for key, value in default_data.items():
        if key not in data:
            data[key] = value
    return data


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def add_task(subject, title, due_date, priority, notes):
    data = load_data()
    task_id = data["next_task_id"]
    data["next_task_id"] += 1
    data["tasks"].append({
        "id": task_id,
        "subject": subject,
        "title": title,
        "due_date": str(due_date),
        "priority": priority,
        "status": "ยังไม่เสร็จ",
        "notes": notes,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })
    save_data(data)


def update_task_status(task_id, new_status):
    data = load_data()
    for task in data["tasks"]:
        if task["id"] == task_id:
            task["status"] = new_status
            break
    save_data(data)


def delete_task(task_id):
    data = load_data()
    data["tasks"] = [t for t in data["tasks"] if t["id"] != task_id]
    save_data(data)


def add_exam(exam_type, subject, exam_date, topics):
    data = load_data()
    exam_id = data["next_exam_id"]
    data["next_exam_id"] += 1
    data["exams"].append({
        "id": exam_id,
        "exam_type": exam_type,
        "subject": subject,
        "exam_date": str(exam_date),
        "topics": topics,
    })
    save_data(data)


def delete_exam(exam_id):
    data = load_data()
    data["exams"] = [e for e in data["exams"] if e["id"] != exam_id]
    save_data(data)


# โหลดข้อมูลทั้งหมด
app_data = load_data()
today = date.today()

# เตรียมข้อมูลการบ้าน
tasks_df = pd.DataFrame(app_data["tasks"])
priority_order = {"สูง": 1, "ปานกลาง": 2, "ต่ำ": 3}
status_order = {"ยังไม่เสร็จ": 0, "เสร็จแล้ว": 1}

if not tasks_df.empty:
    tasks_df["due_date_obj"] = pd.to_datetime(tasks_df["due_date"]).dt.date
    tasks_df["days_left"] = tasks_df["due_date_obj"].apply(lambda d: (d - today).days)
    tasks_df["priority_rank"] = tasks_df["priority"].map(priority_order).fillna(2)
    tasks_df["status_rank"] = tasks_df["status"].map(status_order).fillna(0)
    tasks_df = tasks_df.sort_values(
        by=["status_rank", "due_date_obj", "priority_rank"],
        ascending=[True, True, True]
    )

# เตรียมข้อมูลวันสอบ
exams_df = pd.DataFrame(app_data["exams"])
if not exams_df.empty:
    exams_df["exam_date_obj"] = pd.to_datetime(exams_df["exam_date"]).dt.date
    exams_df["days_left"] = exams_df["exam_date_obj"].apply(lambda d: (d - today).days)
    exams_df = exams_df.sort_values(by=["days_left"], ascending=[True])

# --- แถบด้านข้าง ---
with st.sidebar:
    st.title("📚 Smart Study Planner")
    st.caption("เว็บแอปพลิเคชันช่วยจัดการการบ้านและวางแผนการเรียน")
    st.divider()
    st.markdown("**จัดทำโดย:** กลุ่มที่ 3")
    st.info("งานที่เหลือเวลาส่งไม่เกิน 2 วัน จะถูกแจ้งเตือนอัตโนมัติ")

    if not exams_df.empty:
        upcoming_exams = exams_df[exams_df["days_left"] >= 0]
        if not upcoming_exams.empty:
            nearest = upcoming_exams.iloc[0]
            st.divider()
            st.subheader("🗓️ สอบที่ใกล้ที่สุด")
            days_text = "สอบวันนี้!" if nearest["days_left"] == 0 else f"อีก {nearest['days_left']} วัน"
            st.metric(
                label=f"{nearest['exam_type']} - {nearest['subject']}",
                value=days_text,
                delta=f"วันที่ {nearest['exam_date']}"
            )

# --- ส่วนหัวหน้าเว็บ ---
st.title("📚 ระบบจัดการการบ้านและวางแผนการเรียน")
st.write("จัดการการบ้าน นับถอยหลังวันสอบ และจับเวลาอ่านหนังสือได้ครบในที่เดียว")

tab1, tab2, tab3, tab4 = st.tabs([
    "📋 รายการการบ้าน",
    "➕ เพิ่มการบ้าน",
    "🗓️ นับถอยหลังวันสอบ",
    "⏱️ จับเวลาอ่านหนังสือ",
])

# ==========================================
# แท็บที่ 1: รายการการบ้าน
# ==========================================
with tab1:
    if tasks_df.empty:
        st.info("ยังไม่มีรายการการบ้าน กดที่แท็บ '➕ เพิ่มการบ้าน' เพื่อเริ่มต้นใช้งาน")
    else:
        urgent_tasks = tasks_df[(tasks_df["status"] == "ยังไม่เสร็จ") & (tasks_df["days_left"] <= 2)]
        if not urgent_tasks.empty:
            st.warning(f"⚠️ มีงานเร่งด่วน (เลยกำหนดหรือเหลือไม่เกิน 2 วัน) จำนวน {len(urgent_tasks)} งาน!")

        col_f1, col_f2 = st.columns(2)
        with col_f1:
            filter_status = st.selectbox("กรองตามสถานะ", ["ทั้งหมด", "ยังไม่เสร็จ", "เสร็จแล้ว"])
        with col_f2:
            subjects = ["ทั้งหมด"] + sorted(tasks_df["subject"].unique().tolist())
            filter_subject = st.selectbox("กรองตามรายวิชา", subjects)

        filtered_df = tasks_df.copy()
        if filter_status != "ทั้งหมด":
            filtered_df = filtered_df[filtered_df["status"] == filter_status]
        if filter_subject != "ทั้งหมด":
            filtered_df = filtered_df[filtered_df["subject"] == filter_subject]

        st.divider()

        if filtered_df.empty:
            st.write("ไม่พบรายการที่ตรงกับตัวกรอง")
        else:
            for _, row in filtered_df.iterrows():
                days_left = int(row["days_left"])
                if row["status"] == "เสร็จแล้ว":
                    badge = "✅ เสร็จแล้ว"
                elif days_left < 0:
                    badge = f"🔴 เลยกำหนด {abs(days_left)} วัน"
                elif days_left == 0:
                    badge = "🟠 ส่งวันนี้!"
                elif days_left <= 2:
                    badge = f"🟡 เหลืออีก {days_left} วัน"
                else:
                    badge = f"🟢 เหลืออีก {days_left} วัน"

                with st.container(border=True):
                    c1, c2, c3 = st.columns([5, 2, 2])
                    with c1:
                        st.markdown(f"### [{row['subject']}] {row['title']}")
                        st.caption(
                            f"กำหนดส่ง: {row['due_date']} | ความสำคัญ: **{row['priority']}** | {badge}"
                        )
                        if row["notes"]:
                            st.write(f"📝 รายละเอียด: {row['notes']}")
                    with c2:
                        if row["status"] == "ยังไม่เสร็จ":
                            if st.button("✅ ทำเสร็จแล้ว", key=f"done_{row['id']}"):
                                update_task_status(int(row["id"]), "เสร็จแล้ว")
                                st.rerun()
                        else:
                            if st.button("↩️ ย้อนสถานะ", key=f"undo_{row['id']}"):
                                update_task_status(int(row["id"]), "ยังไม่เสร็จ")
                                st.rerun()
                    with c3:
                        if st.button("🗑️ ลบงาน", key=f"del_{row['id']}"):
                            delete_task(int(row["id"]))
                            st.rerun()

# ==========================================
# แท็บที่ 2: เพิ่มการบ้านใหม่
# ==========================================
with tab2:
    st.subheader("เพิ่มรายการการบ้านหรือภาระงานใหม่")
    with st.form("add_task_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            subject = st.selectbox("รายวิชา", SUBJECT_OPTIONS)
            title = st.text_input("ชื่องาน / หัวข้อการบ้าน", placeholder="เช่น แบบฝึกหัดบทที่ 3 หรือ รายงานกลุ่ม")
        with col2:
            due_date = st.date_input("วันกำหนดส่ง", value=today)
            priority = st.select_slider("ระดับความสำคัญ", options=["ต่ำ", "ปานกลาง", "สูง"], value="ปานกลาง")

        notes = st.text_area("รายละเอียดเพิ่มเติม (ถ้ามี)", placeholder="เช่น ส่งผ่าน Google Classroom ก่อน 16.00 น.")
        submitted = st.form_submit_button("💾 บันทึกการบ้าน")

        if submitted:
            if not title.strip():
                st.error("กรุณากรอกชื่องาน / หัวข้อการบ้านก่อนบันทึก")
            else:
                add_task(subject, title.strip(), due_date, priority, notes.strip())
                st.success(f"บันทึกงาน '{title.strip()}' เรียบร้อยแล้ว!")
                st.rerun()

# ==========================================
# แท็บที่ 3: นับถอยหลังวันสอบ (Exam Countdown)
# ==========================================
with tab3:
    st.subheader("🗓️ นับถอยหลังวันสอบ")

    if not exams_df.empty:
        upcoming_df = exams_df[exams_df["days_left"] >= 0]
        if not upcoming_df.empty:
            st.markdown("#### ⏳ การสอบที่ใกล้จะถึง")
            cols = st.columns(min(3, len(upcoming_df)))
            for idx, (_, ex) in enumerate(upcoming_df.head(3).iterrows()):
                d_left = int(ex["days_left"])
                countdown_label = "สอบวันนี้!" if d_left == 0 else f"อีก {d_left} วัน"
                with cols[idx]:
                    with st.container(border=True):
                        st.metric(
                            label=f"{ex['exam_type']} | {ex['subject']}",
                            value=countdown_label,
                            delta=f"วันสอบ: {ex['exam_date']}"
                        )
            st.divider()

    with st.form("add_exam_form", clear_on_submit=True):
        st.markdown("#### ➕ เพิ่มรายการสอบใหม่")
        ec1, ec2, ec3 = st.columns(3)
        with ec1:
            exam_type = st.selectbox("ประเภทการสอบ", ["สอบกลางภาค", "สอบปลายภาค", "สอบย่อย", "สอบปฏิบัติ"])
        with ec2:
            exam_subject = st.selectbox("รายวิชา", SUBJECT_OPTIONS, key="exam_subject")
        with ec3:
            exam_date = st.date_input("วันสอบ", value=today, key="exam_date")
        exam_topics = st.text_input("เนื้อหาที่ออกสอบ (ถ้ามี)", placeholder="เช่น บทที่ 1 - 3")
        submit_exam = st.form_submit_button("💾 บันทึกวันสอบ")

        if submit_exam:
            add_exam(exam_type, exam_subject, exam_date, exam_topics.strip())
            st.success(f"บันทึกวันสอบวิชา{exam_subject} เรียบร้อยแล้ว!")
            st.rerun()

    st.divider()
    st.markdown("#### รายการวันสอบทั้งหมด")
    if exams_df.empty:
        st.info("ยังไม่มีรายการวันสอบ")
    else:
        for _, ex in exams_df.iterrows():
            d_left = int(ex["days_left"])
            status_txt = f"สอบผ่านไปแล้ว {abs(d_left)} วัน" if d_left < 0 else ("สอบวันนี้!" if d_left == 0 else f"เหลืออีก {d_left} วัน")
            with st.container(border=True):
                c1, c2 = st.columns([6, 2])
                with c1:
                    st.markdown(f"**[{ex['exam_type']}] วิชา{ex['subject']}** — {ex['exam_date']} ({status_txt})")
                    if ex.get("topics"):
                        st.caption(f"เนื้อหา: {ex['topics']}")
                with c2:
                    if st.button("🗑️ ลบ", key=f"del_exam_{ex['id']}"):
                        delete_exam(int(ex["id"]))
                        st.rerun()

# ==========================================
# แท็บที่ 4: ตัวจับเวลาอ่านหนังสือ (Pomodoro)
# ==========================================
with tab4:
    st.subheader("⏱️ ตัวจับเวลาอ่านหนังสือแบบ Pomodoro")
    st.write("อ่านหนังสือ 25 นาที สลับพักสายตา 5 นาที เพื่อช่วยเพิ่มสมาธิ")

    if "pomo_duration" not in st.session_state:
        st.session_state.pomo_duration = 25 * 60
    if "pomo_remaining" not in st.session_state:
        st.session_state.pomo_remaining = 25 * 60
    if "pomo_running" not in st.session_state:
        st.session_state.pomo_running = False
    if "pomo_end_time" not in st.session_state:
        st.session_state.pomo_end_time = None
    if "pomo_mode_name" not in st.session_state:
        st.session_state.pomo_mode_name = "อ่านหนังสือ (25 นาที)"

    def set_pomodoro_mode(minutes, mode_name):
        st.session_state.pomo_duration = minutes * 60
        st.session_state.pomo_remaining = minutes * 60
        st.session_state.pomo_running = False
        st.session_state.pomo_end_time = None
        st.session_state.pomo_mode_name = mode_name

    mc1, mc2, mc3 = st.columns(3)
    with mc1:
        if st.button("📖 อ่านหนังสือ 25 นาที", use_container_width=True):
            set_pomodoro_mode(25, "อ่านหนังสือ (25 นาที)")
    with mc2:
        if st.button("☕ พักสั้น 5 นาที", use_container_width=True):
            set_pomodoro_mode(5, "พักสั้น (5 นาที)")
    with mc3:
        if st.button("🌿 พักยาว 15 นาที", use_container_width=True):
            set_pomodoro_mode(15, "พักยาว (15 นาที)")

    @st.fragment(run_every=1)
    def pomodoro_display():
        if st.session_state.pomo_running and st.session_state.pomo_end_time is not None:
            left = int(round(st.session_state.pomo_end_time - time.time()))
            if left <= 0:
                st.session_state.pomo_remaining = 0
                st.session_state.pomo_running = False
                st.session_state.pomo_end_time = None
                st.success("⏰ หมดเวลาแล้ว!")
            else:
                st.session_state.pomo_remaining = left

        mins, secs = divmod(st.session_state.pomo_remaining, 60)
        elapsed_ratio = 1.0 - (st.session_state.pomo_remaining / st.session_state.pomo_duration) if st.session_state.pomo_duration > 0 else 0.0
        elapsed_ratio = max(0.0, min(1.0, elapsed_ratio))

        with st.container(border=True):
            st.markdown(f"### {st.session_state.pomo_mode_name}")
            st.metric("เวลาที่เหลือ", f"{mins:02d}:{secs:02d}")
            st.progress(elapsed_ratio)

        bc1, bc2, bc3 = st.columns(3)
        with bc1:
            if st.button("▶ เริ่มจับเวลา", use_container_width=True, disabled=st.session_state.pomo_running):
                if st.session_state.pomo_remaining == 0:
                    st.session_state.pomo_remaining = st.session_state.pomo_duration
                st.session_state.pomo_end_time = time.time() + st.session_state.pomo_remaining
                st.session_state.pomo_running = True
                st.rerun()
        with bc2:
            if st.button("⏸ หยุดชั่วคราว", use_container_width=True, disabled=not st.session_state.pomo_running):
                if st.session_state.pomo_end_time is not None:
                    st.session_state.pomo_remaining = max(0, int(round(st.session_state.pomo_end_time - time.time())))
                st.session_state.pomo_running = False
                st.session_state.pomo_end_time = None
                st.rerun()
        with bc3:
            if st.button("🔄 รีเซ็ต", use_container_width=True):
                st.session_state.pomo_remaining = st.session_state.pomo_duration
                st.session_state.pomo_running = False
                st.session_state.pomo_end_time = None
                st.rerun()

    pomodoro_display()
```[cite: 1]

---

### สิ่งที่แก้ไขจากไฟล์ต้นฉบับ:
1. **ลบข้อมูลและฟังก์ชันส่วนเกิน:** เอา `DEFAULT_TIMETABLE`, `DEFAULT_GPA_COURSES`, `save_timetable()` และ `save_gpa_courses()` ออก และปรับ `get_default_data()` ให้เก็บเฉพาะ `next_task_id`, `next_exam_id`, `tasks`, และ `exams`
2. **ลดจำนวนแท็บ:** จาก 7 แท็บ เหลือ 4 แท็บ (`tab1` รายการการบ้าน, `tab2` เพิ่มการบ้าน, `tab3` นับถอยหลังวันสอบ, `tab4` จับเวลาอ่านหนังสือ)
3. **ปรับข้อความส่วนหัวหน้าเว็บ:** ลบคำว่า "ดูตารางเรียน คำนวณเกรดเฉลี่ย" ออกให้ตรงกับฟีเจอร์ที่เหลืออยู่จริง[cite: 1]

คุณสามารถคัดลอกโค้ดนี้ไปวางทับในไฟล์ `main.py` บน GitHub ได้เลยครับ ส่วน Prompt และโค้ด Flowchart จากข้อความก่อนหน้านี้ตรงกับโค้ดเวอร์ชัน 4 แท็บนี้แล้ว 100% ครับ
