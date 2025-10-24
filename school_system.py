# school_system.py
# Minimal prototype for School Management System (educational)
# Uses: dict (hash table), deque (queue), AVL-like sorted list for fees (simple),
# stack (list), heapq (heap), adjacency matrix via dict-of-dicts.

from collections import deque, defaultdict, namedtuple
import heapq
import bisect
import datetime
import uuid

# ---------------------------
# Data models (simple)
# ---------------------------
Student = namedtuple('Student', ['id','name','email','year'])
Course = namedtuple('Course', ['id','title','capacity'])

# ---------------------------
# StudentRegistry (Hash Table)
# ---------------------------
class StudentRegistry:
    def __init__(self):
        self._students = {}  # dict student_id -> Student

    def add(self, name, email, year):
        sid = str(uuid.uuid4())[:8]
        self._students[sid] = Student(sid, name, email, year)
        return self._students[sid]

    def get(self, sid):
        return self._students.get(sid)

    def remove(self, sid):
        return self._students.pop(sid, None)

    def find_by_email(self, email):
        for s in self._students.values():
            if s.email == email:
                return s
        return None

# ---------------------------
# CourseScheduling (Queue / Circular array emulated)
# ---------------------------
class CourseScheduling:
    def __init__(self):
        # course_id -> {'info': Course, 'queue': deque, 'enrolled': set}
        self._courses = {}

    def add_course(self, title, capacity):
        cid = str(uuid.uuid4())[:6]
        self._courses[cid] = {'info': Course(cid, title, capacity),
                              'queue': deque(),
                              'enrolled': set()}
        return self._courses[cid]['info']

    def register(self, cid, student_id):
        course = self._courses.get(cid)
        if not course:
            return False, "Course not found"
        if len(course['enrolled']) < course['info'].capacity:
            course['enrolled'].add(student_id)
            return True, "Enrolled"
        else:
            course['queue'].append(student_id)
            return True, "Queued (course full)"

    def drop(self, cid, student_id):
        course = self._courses.get(cid)
        if not course: return False
        if student_id in course['enrolled']:
            course['enrolled'].remove(student_id)
            # fill from queue if possible
            if course['queue']:
                next_sid = course['queue'].popleft()
                course['enrolled'].add(next_sid)
            return True
        try:
            course['queue'].remove(student_id)
            return True
        except ValueError:
            return False

    def roster(self, cid):
        c = self._courses.get(cid)
        if not c: return None
        return list(c['enrolled']), list(c['queue'])

# ---------------------------
# FeeTracking (sorted list as BST/AVL substitute)
# Uses bisect to keep payments sorted by date
# ---------------------------
class FeeTracking:
    def __init__(self):
        # maintain list of tuples sorted by date: (date_iso, {payment})
        self._dates = []    # list of date strings for bisect
        self._payments = [] # list of lists of payments for that date

    def record_payment(self, student_id, amount, date=None):
        date = date or datetime.date.today().isoformat()
        payment = {'student_id': student_id, 'amount': amount, 'date': date}
        i = bisect.bisect_left(self._dates, date)
        if i < len(self._dates) and self._dates[i] == date:
            self._payments[i].append(payment)
        else:
            self._dates.insert(i, date)
            self._payments.insert(i, [payment])
        return payment

    def payments_between(self, start_date, end_date):
        i = bisect.bisect_left(self._dates, start_date)
        j = bisect.bisect_right(self._dates, end_date)
        res = []
        for k in range(i, j):
            res.extend(self._payments[k])
        return res

    def total_paid_by(self, student_id):
        total = 0
        for lst in self._payments:
            for p in lst:
                if p['student_id'] == student_id:
                    total += p['amount']
        return total

# ---------------------------
# LibrarySystem (HashMap + Stack)
# ---------------------------
class LibrarySystem:
    def __init__(self):
        # isbn -> {'title':..., 'copies':int, 'borrowed':set(student_ids)}
        self._books = {}
        # student_id -> stack (list) of borrowed ISBNs in order (LIFO)
        self._borrow_history = defaultdict(list)

    def add_book(self, isbn, title, copies=1):
        self._books[isbn] = {'title': title, 'copies': copies, 'borrowed': set()}

    def available(self, isbn):
        b = self._books.get(isbn)
        if not b: return 0
        return b['copies'] - len(b['borrowed'])

    def borrow(self, isbn, student_id):
        b = self._books.get(isbn)
        if not b: return False, "ISBN not found"
        if self.available(isbn) <= 0:
            return False, "No copies available"
        b['borrowed'].add(student_id)
        self._borrow_history[student_id].append(isbn)  # stack push
        return True, "Borrowed"

    def return_book(self, isbn, student_id):
        b = self._books.get(isbn)
        if not b or student_id not in b['borrowed']:
            return False, "Not borrowed"
        b['borrowed'].remove(student_id)
        # pop from student's borrow stack if top matches
        stack = self._borrow_history[student_id]
        if stack and stack[-1] == isbn:
            stack.pop()
        else:
            # if not top, try remove (still valid)
            try:
                stack.remove(isbn)
            except ValueError:
                pass
        return True, "Returned"

# ---------------------------
# PerformanceAnalytics (Heap + matrix)
# ---------------------------
class PerformanceAnalytics:
    def __init__(self):
        # student_id -> {course_id: grade}
        self._grades = defaultdict(dict)
        # simple adjacency-like correlation storage if needed
        self._subject_matrix = defaultdict(lambda: defaultdict(list))

    def add_grade(self, student_id, course_id, grade):
        self._grades[student_id][course_id] = grade
        self._subject_matrix[course_id]['grades'].append((student_id, grade))

    def top_k_students(self, k=3):
        # compute average grade per student and use heap
        heap = []
        for sid, courses in self._grades.items():
            avg = sum(courses.values()) / len(courses)
            heapq.heappush(heap, (-avg, sid))
        res = []
        for _ in range(min(k, len(heap))):
            avg_neg, sid = heapq.heappop(heap)
            res.append((sid, -avg_neg))
        return res

    def course_average(self, course_id):
        total = 0
        count = 0
        for sid, courses in self._grades.items():
            if course_id in courses:
                total += courses[course_id]
                count += 1
        return (total / count) if count else None

# ---------------------------
# Controller to glue modules
# ---------------------------
class SchoolController:
    def __init__(self):
        self.students = StudentRegistry()
        self.courses = CourseScheduling()
        self.fees = FeeTracking()
        self.library = LibrarySystem()
        self.analytics = PerformanceAnalytics()

# ---------------------------
# Sample usage (creates dummy data)
# ---------------------------
if __name__ == '__main__':
    ctrl = SchoolController()

    # add students
    s1 = ctrl.students.add("Alice Kimani", "alice@example.com", 2)
    s2 = ctrl.students.add("Brian Otieno", "brian@example.com", 2)

    # courses
    c = ctrl.courses.add_course("Intro to DS", capacity=1)

    # enroll
    print("Enroll s1:", ctrl.courses.register(c.id, s1.id))  # should enroll
    print("Enroll s2:", ctrl.courses.register(c.id, s2.id))  # should queue

    # payments
    ctrl.fees.record_payment(s1.id, 1000, "2025-10-01")
    ctrl.fees.record_payment(s2.id, 500, "2025-10-02")
    print("Total paid by s1:", ctrl.fees.total_paid_by(s1.id))

    # library
    ctrl.library.add_book("ISBN123", "Data Structures in Python", copies=1)
    print("Borrow s2:", ctrl.library.borrow("ISBN123", s2.id))
    print("Available ISBN123:", ctrl.library.available("ISBN123"))
    print("Return s2:", ctrl.library.return_book("ISBN123", s2.id))
    print("Available after return:", ctrl.library.available("ISBN123"))

    # analytics
    ctrl.analytics.add_grade(s1.id, c.id, 85)
    ctrl.analytics.add_grade(s2.id, c.id, 90)
    print("Top students:", ctrl.analytics.top_k_students(2))
