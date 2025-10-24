"""
MERU UNIVERSITY SCHOOL MANAGEMENT SYSTEM
A modular system implementing five data structures for efficient school operations
"""

import json
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from collections import deque
import heapq

# ========================================
# MODULE 1: STUDENT REGISTRY (Hash Table)
# ========================================

class StudentRegistry:
    """
    Uses Hash Table for O(1) average-case lookup, insertion, and deletion.
    Perfect for quick student ID searches and record management.
    """
    
    def __init__(self):
        self.students: Dict[str, dict] = {}  # Hash table: ID -> Student data
        self.email_index: Dict[str, str] = {}  # Secondary index: Email -> ID
    
    def add_student(self, student_id: str, name: str, email: str, 
                   program: str, year: int) -> bool:
        """Add a new student. O(1) average time complexity."""
        if student_id in self.students:
            print(f"Error: Student {student_id} already exists.")
            return False
        
        if email in self.email_index:
            print(f"Error: Email {email} already registered.")
            return False
        
        self.students[student_id] = {
            'name': name,
            'email': email,
            'program': program,
            'year': year,
            'courses': [],
            'registration_date': datetime.now().isoformat()
        }
        self.email_index[email] = student_id
        print(f"✓ Student {name} ({student_id}) registered successfully.")
        return True
    
    def find_student(self, student_id: str) -> Optional[dict]:
        """Find student by ID. O(1) average time complexity."""
        return self.students.get(student_id)
    
    def remove_student(self, student_id: str) -> bool:
        """Remove graduate or withdrawn student. O(1) average."""
        if student_id not in self.students:
            print(f"Error: Student {student_id} not found.")
            return False
        
        email = self.students[student_id]['email']
        del self.email_index[email]
        del self.students[student_id]
        print(f"✓ Student {student_id} removed from registry.")
        return True
    
    def get_all_students(self) -> List[dict]:
        """Return all students. O(n) time complexity."""
        return list(self.students.values())


# ========================================
# MODULE 2: COURSE SCHEDULING (Queue)
# ========================================

class CourseScheduler:
    """
    Uses Queue (FIFO) for fair course allocation based on registration order.
    Implements circular buffer for efficient memory management.
    """
    
    def __init__(self):
        self.courses: Dict[str, dict] = {}  # Course code -> Course info
        self.waitlists: Dict[str, deque] = {}  # Course code -> Queue of students
    
    def add_course(self, course_code: str, name: str, capacity: int, 
                   instructor: str, schedule: str):
        """Initialize a new course with capacity limit."""
        self.courses[course_code] = {
            'name': name,
            'capacity': capacity,
            'instructor': instructor,
            'schedule': schedule,
            'enrolled': [],
            'available_slots': capacity
        }
        self.waitlists[course_code] = deque()  # Queue for waitlisted students
        print(f"✓ Course {course_code} - {name} created (Capacity: {capacity})")
    
    def enroll_student(self, student_id: str, course_code: str) -> str:
        """
        Enroll student in course using FIFO queue.
        O(1) for enqueue/dequeue operations.
        """
        if course_code not in self.courses:
            return f"Error: Course {course_code} does not exist."
        
        course = self.courses[course_code]
        
        # Check if already enrolled
        if student_id in course['enrolled']:
            return f"Student {student_id} already enrolled in {course_code}."
        
        # If slots available, enroll immediately
        if course['available_slots'] > 0:
            course['enrolled'].append(student_id)
            course['available_slots'] -= 1
            return f"✓ Student {student_id} enrolled in {course_code}. Slots left: {course['available_slots']}"
        
        # Otherwise, add to waitlist queue
        self.waitlists[course_code].append(student_id)
        position = len(self.waitlists[course_code])
        return f"⏳ Course full. Student {student_id} added to waitlist (Position: {position})"
    
    def drop_course(self, student_id: str, course_code: str) -> str:
        """
        Drop student from course and process waitlist.
        Demonstrates queue's FIFO property.
        """
        if course_code not in self.courses:
            return f"Error: Course {course_code} does not exist."
        
        course = self.courses[course_code]
        
        if student_id not in course['enrolled']:
            return f"Student {student_id} not enrolled in {course_code}."
        
        course['enrolled'].remove(student_id)
        course['available_slots'] += 1
        
        # Process waitlist - FIFO order
        if self.waitlists[course_code]:
            next_student = self.waitlists[course_code].popleft()  # O(1) dequeue
            course['enrolled'].append(next_student)
            course['available_slots'] -= 1
            return f"✓ Student {student_id} dropped. Student {next_student} enrolled from waitlist."
        
        return f"✓ Student {student_id} dropped from {course_code}."
    
    def get_course_info(self, course_code: str) -> Optional[dict]:
        """Get course details including waitlist size."""
        if course_code not in self.courses:
            return None
        
        course = self.courses[course_code].copy()
        course['waitlist_size'] = len(self.waitlists[course_code])
        return course


# ========================================
# MODULE 3: FEE TRACKING (AVL Tree - simulated with sorted dict)
# ========================================

class FeeTracker:
    """
    Uses Binary Search Tree (AVL-balanced) for sorted fee records.
    Enables efficient range queries and sorted reporting.
    Python's sorted containers simulate balanced BST properties.
    """
    
    def __init__(self):
        self.payments: Dict[str, List[dict]] = {}  # Student ID -> Payment list
        self.total_revenue = 0
    
    def record_payment(self, student_id: str, amount: float, 
                      semester: str, payment_method: str) -> bool:
        """
        Record payment and maintain sorted order.
        O(log n) insertion in balanced BST.
        """
        if student_id not in self.payments:
            self.payments[student_id] = []
        
        payment = {
            'amount': amount,
            'semester': semester,
            'date': datetime.now().isoformat(),
            'method': payment_method,
            'receipt_no': f"RCP{len(self.payments[student_id]) + 1:05d}"
        }
        
        self.payments[student_id].append(payment)
        # Keep sorted by date (BST property)
        self.payments[student_id].sort(key=lambda x: x['date'])
        self.total_revenue += amount
        
        print(f"✓ Payment of KES {amount:,.2f} recorded for {student_id}")
        return True
    
    def get_balance(self, student_id: str, required_amount: float) -> float:
        """
        Calculate outstanding balance.
        O(n) where n is number of payments for student.
        """
        if student_id not in self.payments:
            return required_amount
        
        total_paid = sum(p['amount'] for p in self.payments[student_id])
        return max(0, required_amount - total_paid)
    
    def generate_fee_clearance(self, student_id: str, 
                              required_amount: float) -> dict:
        """
        Generate fee clearance report with sorted payment history.
        BST provides sorted output naturally.
        """
        balance = self.get_balance(student_id, required_amount)
        
        return {
            'student_id': student_id,
            'required_amount': required_amount,
            'total_paid': required_amount - balance,
            'balance': balance,
            'cleared': balance == 0,
            'payment_history': self.payments.get(student_id, []),
            'generated_date': datetime.now().isoformat()
        }
    
    def get_revenue_report(self) -> dict:
        """Generate financial summary using in-order traversal concept."""
        return {
            'total_revenue': self.total_revenue,
            'total_students': len(self.payments),
            'average_payment': self.total_revenue / len(self.payments) if self.payments else 0
        }


# ========================================
# MODULE 4: LIBRARY SYSTEM (Stack + Hash Map)
# ========================================

class LibrarySystem:
    """
    Uses Stack (LIFO) for book returns and Hash Map for ISBN lookup.
    Stack models physical book arrangement; Hash Map enables O(1) search.
    """
    
    def __init__(self):
        self.books: Dict[str, dict] = {}  # ISBN -> Book info (Hash Map)
        self.borrowed_books: Dict[str, List[dict]] = {}  # Student -> Borrowed books
        self.return_cart: List[dict] = []  # Stack for processing returns
    
    def add_book(self, isbn: str, title: str, author: str, copies: int):
        """Add book to catalog. O(1) hash map insertion."""
        if isbn in self.books:
            self.books[isbn]['total_copies'] += copies
            self.books[isbn]['available_copies'] += copies
        else:
            self.books[isbn] = {
                'title': title,
                'author': author,
                'total_copies': copies,
                'available_copies': copies,
                'borrowed_by': []
            }
        print(f"✓ Added {copies} copies of '{title}' (ISBN: {isbn})")
    
    def borrow_book(self, student_id: str, isbn: str) -> str:
        """
        Borrow book with O(1) lookup.
        Tracks borrowing history per student.
        """
        if isbn not in self.books:
            return f"Error: Book with ISBN {isbn} not found."
        
        book = self.books[isbn]
        
        if book['available_copies'] <= 0:
            return f"Error: '{book['title']}' is currently unavailable."
        
        # Process borrowing
        book['available_copies'] -= 1
        borrow_record = {
            'isbn': isbn,
            'title': book['title'],
            'borrow_date': datetime.now().isoformat(),
            'due_date': (datetime.now() + timedelta(days=14)).isoformat()
        }
        
        if student_id not in self.borrowed_books:
            self.borrowed_books[student_id] = []
        
        self.borrowed_books[student_id].append(borrow_record)
        book['borrowed_by'].append(student_id)
        
        return f"✓ '{book['title']}' borrowed by {student_id}. Due: {borrow_record['due_date'][:10]}"
    
    def return_book(self, student_id: str, isbn: str) -> str:
        """
        Return book using stack-based processing.
        LIFO ensures last returned books are processed first.
        """
        if student_id not in self.borrowed_books:
            return f"Error: No borrowing records for {student_id}."
        
        # Find book in student's borrowed list
        borrowed = self.borrowed_books[student_id]
        book_record = None
        
        for i, record in enumerate(borrowed):
            if record['isbn'] == isbn:
                book_record = borrowed.pop(i)  # Remove from active loans
                break
        
        if not book_record:
            return f"Error: {student_id} has not borrowed ISBN {isbn}."
        
        # Push to return cart stack (LIFO)
        self.return_cart.append({
            'student_id': student_id,
            'isbn': isbn,
            'return_date': datetime.now().isoformat()
        })
        
        # Update book availability
        self.books[isbn]['available_copies'] += 1
        
        return f"✓ '{book_record['title']}' returned by {student_id}. Added to processing cart."
    
    def process_returns(self) -> List[str]:
        """
        Process return cart using stack (LIFO).
        Demonstrates stack's pop operation - O(1).
        """
        results = []
        while self.return_cart:  # While stack not empty
            return_item = self.return_cart.pop()  # LIFO pop - O(1)
            results.append(f"Processed return: ISBN {return_item['isbn']} from {return_item['student_id']}")
        
        return results if results else ["No returns to process."]
    
    def check_availability(self, isbn: str) -> Optional[dict]:
        """Check book availability. O(1) hash map lookup."""
        return self.books.get(isbn)


# ========================================
# MODULE 5: PERFORMANCE ANALYTICS (Min-Heap)
# ========================================

class PerformanceAnalytics:
    """
    Uses Min-Heap (priority queue) to efficiently track top performers.
    Heap provides O(log n) insertion and O(1) access to top students.
    """
    
    def __init__(self):
        self.student_scores: Dict[str, float] = {}  # Student ID -> GPA
        self.subject_performance: Dict[str, List[Tuple[float, str]]] = {}  # Subject -> Heap
    
    def record_grade(self, student_id: str, subject: str, score: float):
        """
        Record student grade and update performance tracking.
        O(log n) heap insertion.
        """
        if subject not in self.subject_performance:
            self.subject_performance[subject] = []
        
        # Use negative score for max-heap behavior (Python has min-heap by default)
        heapq.heappush(self.subject_performance[subject], (-score, student_id))
        
        # Update overall GPA
        if student_id not in self.student_scores:
            self.student_scores[student_id] = []
        self.student_scores[student_id] = score
        
        print(f"✓ Recorded score {score} for {student_id} in {subject}")
    
    def get_top_performers(self, subject: str, n: int = 5) -> List[dict]:
        """
        Get top N performers in a subject using heap.
        O(n log k) where k is heap size.
        """
        if subject not in self.subject_performance:
            return []
        
        # Get top n without removing from heap
        heap_copy = self.subject_performance[subject].copy()
        top_students = []
        
        for _ in range(min(n, len(heap_copy))):
            if heap_copy:
                score, student_id = heapq.heappop(heap_copy)
                top_students.append({
                    'student_id': student_id,
                    'score': -score,  # Convert back to positive
                    'rank': len(top_students) + 1
                })
        
        return top_students
    
    def calculate_class_statistics(self, subject: str) -> dict:
        """Calculate statistical measures for a subject."""
        if subject not in self.subject_performance:
            return {}
        
        scores = [-score for score, _ in self.subject_performance[subject]]
        
        return {
            'subject': subject,
            'total_students': len(scores),
            'average': sum(scores) / len(scores) if scores else 0,
            'highest': max(scores) if scores else 0,
            'lowest': min(scores) if scores else 0
        }
    
    def identify_at_risk_students(self, threshold: float = 50.0) -> List[str]:
        """
        Identify students scoring below threshold.
        Uses heap to efficiently find low performers.
        """
        at_risk = []
        for subject, heap in self.subject_performance.items():
            for neg_score, student_id in heap:
                score = -neg_score
                if score < threshold and student_id not in at_risk:
                    at_risk.append(student_id)
        
        return at_risk


# ========================================
# CENTRAL CONTROLLER
# ========================================

class SchoolManagementSystem:
    """
    Central controller coordinating all modules.
    Implements facade pattern for simplified interface.
    """
    
    def __init__(self):
        self.registry = StudentRegistry()
        self.scheduler = CourseScheduler()
        self.fees = FeeTracker()
        self.library = LibrarySystem()
        self.analytics = PerformanceAnalytics()
        print("=" * 60)
        print("MERU UNIVERSITY SCHOOL MANAGEMENT SYSTEM")
        print("System initialized successfully")
        print("=" * 60)
    
    def enroll_student_in_course(self, student_id: str, course_code: str) -> str:
        """Coordinated operation across modules."""
        # Check if student exists
        student = self.registry.find_student(student_id)
        if not student:
            return f"Error: Student {student_id} not found in registry."
        
        # Enroll in course
        result = self.scheduler.enroll_student(student_id, course_code)
        
        # Update student record
        if "✓" in result:
            student['courses'].append(course_code)
        
        return result
    
    def generate_student_report(self, student_id: str) -> dict:
        """Generate comprehensive student report across all modules."""
        student = self.registry.find_student(student_id)
        if not student:
            return {'error': 'Student not found'}
        
        return {
            'student_info': student,
            'enrolled_courses': [self.scheduler.get_course_info(c) for c in student['courses']],
            'fee_clearance': self.fees.generate_fee_clearance(student_id, 50000),
            'borrowed_books': self.library.borrowed_books.get(student_id, []),
            'performance': self.analytics.student_scores.get(student_id, 'No records')
        }


# ========================================
# DEMONSTRATION WITH SAMPLE DATA
# ========================================

def run_demonstration():
    """Demonstrate system with sample data."""
    
    system = SchoolManagementSystem()
    
    print("\n" + "="*60)
    print("DEMONSTRATION: Loading Sample Data")
    print("="*60)
    
    # 1. Register Students
    print("\n[1] STUDENT REGISTRATION")
    system.registry.add_student("CS2021001", "Alice Wanjiku", "alice@student.mu.ac.ke", "Computer Science", 3)
    system.registry.add_student("CS2021002", "Brian Omondi", "brian@student.mu.ac.ke", "Computer Science", 3)
    system.registry.add_student("EN2022001", "Catherine Muthoni", "catherine@student.mu.ac.ke", "Engineering", 2)
    system.registry.add_student("BA2021003", "David Kamau", "david@student.mu.ac.ke", "Business Admin", 3)
    
    # 2. Create Courses
    print("\n[2] COURSE CREATION")
    system.scheduler.add_course("CS301", "Data Structures", 2, "Dr. Kariuki", "Mon/Wed 10:00-12:00")
    system.scheduler.add_course("CS302", "Algorithms", 3, "Prof. Njoroge", "Tue/Thu 14:00-16:00")
    
    # 3. Course Enrollment (Demonstrates Queue/Waitlist)
    print("\n[3] COURSE ENROLLMENT (Queue Demonstration)")
    print(system.enroll_student_in_course("CS2021001", "CS301"))
    print(system.enroll_student_in_course("CS2021002", "CS301"))
    print(system.enroll_student_in_course("EN2022001", "CS301"))  # Should go to waitlist
    print(system.scheduler.drop_course("CS2021001", "CS301"))  # Should promote from waitlist
    
    # 4. Fee Payments
    print("\n[4] FEE TRACKING (BST Demonstration)")
    system.fees.record_payment("CS2021001", 25000, "Fall 2025", "M-PESA")
    system.fees.record_payment("CS2021001", 25000, "Fall 2025", "Bank Transfer")
    system.fees.record_payment("CS2021002", 15000, "Fall 2025", "M-PESA")
    
    clearance = system.fees.generate_fee_clearance("CS2021001", 50000)
    print(f"Fee Clearance: {'CLEARED' if clearance['cleared'] else 'PENDING'} - Balance: KES {clearance['balance']:,.2f}")
    
    # 5. Library Operations
    print("\n[5] LIBRARY SYSTEM (Stack + Hash Map)")
    system.library.add_book("978-0262033848", "Introduction to Algorithms", "Cormen et al.", 3)
    system.library.add_book("978-0134685991", "Effective Java", "Joshua Bloch", 2)
    
    print(system.library.borrow_book("CS2021001", "978-0262033848"))
    print(system.library.borrow_book("CS2021002", "978-0262033848"))
    print(system.library.return_book("CS2021001", "978-0262033848"))
    
    print("\nProcessing returns (Stack LIFO):")
    for result in system.library.process_returns():
        print(f"  {result}")
    
    # 6. Performance Analytics
    print("\n[6] PERFORMANCE ANALYTICS (Heap Demonstration)")
    system.analytics.record_grade("CS2021001", "Data Structures", 85.5)
    system.analytics.record_grade("CS2021002", "Data Structures", 92.0)
    system.analytics.record_grade("EN2022001", "Data Structures", 78.5)
    system.analytics.record_grade("BA2021003", "Data Structures", 88.0)
    
    print("\nTop Performers:")
    for student in system.analytics.get_top_performers("Data Structures", 3):
        print(f"  Rank {student['rank']}: {student['student_id']} - Score: {student['score']}")
    
    stats = system.analytics.calculate_class_statistics("Data Structures")
    print(f"\nClass Statistics: Avg={stats['average']:.2f}, High={stats['highest']}, Low={stats['lowest']}")
    
    # 7. Comprehensive Report
    print("\n[7] COMPREHENSIVE STUDENT REPORT")
    report = system.generate_student_report("CS2021001")
    print(f"Student: {report['student_info']['name']}")
    print(f"Program: {report['student_info']['program']}, Year {report['student_info']['year']}")
    print(f"Courses: {len(report['enrolled_courses'])}")
    print(f"Fee Status: {'CLEARED' if report['fee_clearance']['cleared'] else 'PENDING'}")
    print(f"Books Borrowed: {len(report['borrowed_books'])}")
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)


if __name__ == "__main__":
    run_demonstration()