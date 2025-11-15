import requests
import sys
import json
from datetime import datetime

class TaskManagerAPITester:
    def __init__(self, base_url="https://tailgo-jsapp.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.created_task_ids = []

    def run_test(self, name, method, endpoint, expected_status, data=None, task_id=None):
        """Run a single API test"""
        if task_id:
            url = f"{self.api_url}/{endpoint}/{task_id}"
        else:
            url = f"{self.api_url}/{endpoint}"
            
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if method == 'POST' and 'id' in response_data:
                        self.created_task_ids.append(response_data['id'])
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Response: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_api_root(self):
        """Test API root endpoint"""
        return self.run_test("API Root", "GET", "", 200)

    def test_get_all_tasks(self):
        """Test getting all tasks"""
        success, data = self.run_test("Get All Tasks", "GET", "tasks", 200)
        if success:
            print(f"   Found {len(data)} tasks")
            return True, data
        return False, []

    def test_create_task(self, title, description="", priority="medium"):
        """Test creating a new task"""
        task_data = {
            "title": title,
            "description": description,
            "priority": priority
        }
        success, data = self.run_test("Create Task", "POST", "tasks", 200, data=task_data)
        if success and 'id' in data:
            print(f"   Created task with ID: {data['id']}")
            return True, data
        return False, {}

    def test_get_task_by_id(self, task_id):
        """Test getting a specific task by ID"""
        return self.run_test("Get Task by ID", "GET", "tasks", 200, task_id=task_id)

    def test_update_task(self, task_id, updates):
        """Test updating a task"""
        return self.run_test("Update Task", "PUT", "tasks", 200, data=updates, task_id=task_id)

    def test_delete_task(self, task_id):
        """Test deleting a task"""
        return self.run_test("Delete Task", "DELETE", "tasks", 200, task_id=task_id)

    def test_create_task_validation(self):
        """Test task creation validation (empty title)"""
        task_data = {
            "title": "",
            "description": "Task with empty title",
            "priority": "high"
        }
        # This should fail validation, but let's see what the API returns
        success, data = self.run_test("Create Task - Empty Title", "POST", "tasks", 422, data=task_data)
        return success

    def test_get_nonexistent_task(self):
        """Test getting a non-existent task"""
        fake_id = "non-existent-task-id"
        return self.run_test("Get Non-existent Task", "GET", "tasks", 404, task_id=fake_id)

    def test_update_nonexistent_task(self):
        """Test updating a non-existent task"""
        fake_id = "non-existent-task-id"
        updates = {"title": "Updated title"}
        return self.run_test("Update Non-existent Task", "PUT", "tasks", 404, data=updates, task_id=fake_id)

    def test_delete_nonexistent_task(self):
        """Test deleting a non-existent task"""
        fake_id = "non-existent-task-id"
        return self.run_test("Delete Non-existent Task", "DELETE", "tasks", 404, task_id=fake_id)

def main():
    print("🚀 Starting Task Manager API Tests")
    print("=" * 50)
    
    tester = TaskManagerAPITester()
    
    # Test API root
    tester.test_api_root()
    
    # Test getting all tasks (should show demo data)
    success, initial_tasks = tester.test_get_all_tasks()
    
    # Test creating tasks with different priorities
    test_tasks = [
        ("Test High Priority Task", "This is a high priority test task", "high"),
        ("Test Medium Priority Task", "This is a medium priority test task", "medium"),
        ("Test Low Priority Task", "This is a low priority test task", "low"),
        ("Simple Task", "", "medium")  # Task with no description
    ]
    
    created_tasks = []
    for title, desc, priority in test_tasks:
        success, task_data = tester.test_create_task(title, desc, priority)
        if success:
            created_tasks.append(task_data)
    
    # Test getting tasks by ID
    for task in created_tasks:
        if 'id' in task:
            tester.test_get_task_by_id(task['id'])
    
    # Test updating tasks
    if created_tasks:
        first_task = created_tasks[0]
        if 'id' in first_task:
            # Test updating title and description
            updates = {
                "title": "Updated Task Title",
                "description": "Updated description"
            }
            tester.test_update_task(first_task['id'], updates)
            
            # Test toggling completion status
            completion_update = {"completed": True}
            tester.test_update_task(first_task['id'], completion_update)
            
            # Test changing priority
            priority_update = {"priority": "low"}
            tester.test_update_task(first_task['id'], priority_update)
    
    # Test validation and error cases
    tester.test_create_task_validation()
    tester.test_get_nonexistent_task()
    tester.test_update_nonexistent_task()
    tester.test_delete_nonexistent_task()
    
    # Test deleting created tasks (cleanup)
    for task in created_tasks:
        if 'id' in task:
            tester.test_delete_task(task['id'])
    
    # Final results
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} tests passed")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        return 0
    else:
        print(f"❌ {tester.tests_run - tester.tests_passed} tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())