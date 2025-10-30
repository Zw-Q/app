#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Furina Bio Link App
Tests all API endpoints with proper error handling and validation
"""

import requests
import json
import sys
from datetime import datetime

# Backend URL from frontend/.env
BACKEND_URL = "https://furina-shinigami.preview.emergentagent.com/api"

class FurinaBioAPITester:
    def __init__(self):
        self.session = requests.Session()
        self.test_results = []
        self.created_link_id = None
        
    def log_test(self, test_name, success, details, response_data=None):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        if response_data:
            result["response_data"] = response_data
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {details}")
        if response_data and not success:
            print(f"   Response: {response_data}")
    
    def test_root_endpoint(self):
        """Test GET /api/ - Root endpoint"""
        try:
            response = self.session.get(f"{BACKEND_URL}/")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("message") == "Furina Bio API":
                    self.log_test("Root Endpoint", True, "Returns correct message", data)
                    return True
                else:
                    self.log_test("Root Endpoint", False, f"Incorrect message: {data}", data)
                    return False
            else:
                self.log_test("Root Endpoint", False, f"HTTP {response.status_code}", response.text)
                return False
                
        except Exception as e:
            self.log_test("Root Endpoint", False, f"Connection error: {str(e)}")
            return False
    
    def test_get_profile(self):
        """Test GET /api/profile - Get bio profile"""
        try:
            response = self.session.get(f"{BACKEND_URL}/profile")
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ["id", "name", "description", "profile_image", "created_at", "updated_at"]
                
                missing_fields = [field for field in required_fields if field not in data]
                if missing_fields:
                    self.log_test("Get Profile", False, f"Missing fields: {missing_fields}", data)
                    return False
                
                if data.get("name") == "Furina" and "Hydro Archon" in data.get("description", ""):
                    self.log_test("Get Profile", True, "Profile retrieved with all required fields", data)
                    return True
                else:
                    self.log_test("Get Profile", False, "Profile data doesn't match expected Furina profile", data)
                    return False
            else:
                self.log_test("Get Profile", False, f"HTTP {response.status_code}", response.text)
                return False
                
        except Exception as e:
            self.log_test("Get Profile", False, f"Connection error: {str(e)}")
            return False
    
    def test_get_links(self):
        """Test GET /api/links - Get all social links"""
        try:
            response = self.session.get(f"{BACKEND_URL}/links")
            
            if response.status_code == 200:
                data = response.json()
                
                if not isinstance(data, list):
                    self.log_test("Get Links", False, "Response is not a list", data)
                    return False
                
                if len(data) < 5:
                    self.log_test("Get Links", False, f"Expected at least 5 links, got {len(data)}", data)
                    return False
                
                # Check for expected social links
                expected_platforms = ["Facebook", "Discord", "Steam", "GitHub", "YouTube"]
                found_platforms = [link.get("title") for link in data]
                
                missing_platforms = [p for p in expected_platforms if p not in found_platforms]
                if missing_platforms:
                    self.log_test("Get Links", False, f"Missing platforms: {missing_platforms}", data)
                    return False
                
                # Check if links are sorted by order
                orders = [link.get("order", 0) for link in data]
                if orders != sorted(orders):
                    self.log_test("Get Links", False, "Links are not sorted by order field", data)
                    return False
                
                # Validate link structure
                required_fields = ["id", "title", "url", "icon_type", "order", "created_at"]
                for i, link in enumerate(data):
                    missing_fields = [field for field in required_fields if field not in link]
                    if missing_fields:
                        self.log_test("Get Links", False, f"Link {i} missing fields: {missing_fields}", data)
                        return False
                
                self.log_test("Get Links", True, f"Retrieved {len(data)} links with correct structure and sorting", data)
                return True
            else:
                self.log_test("Get Links", False, f"HTTP {response.status_code}", response.text)
                return False
                
        except Exception as e:
            self.log_test("Get Links", False, f"Connection error: {str(e)}")
            return False
    
    def test_create_link(self):
        """Test POST /api/links - Create new social link"""
        try:
            new_link_data = {
                "title": "Twitter",
                "url": "https://twitter.com/furina_official",
                "icon_type": "twitter",
                "order": 6
            }
            
            response = self.session.post(
                f"{BACKEND_URL}/links",
                json=new_link_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate response structure
                required_fields = ["id", "title", "url", "icon_type", "order", "created_at"]
                missing_fields = [field for field in required_fields if field not in data]
                if missing_fields:
                    self.log_test("Create Link", False, f"Response missing fields: {missing_fields}", data)
                    return False
                
                # Validate data matches input
                for key, value in new_link_data.items():
                    if data.get(key) != value:
                        self.log_test("Create Link", False, f"Field {key} mismatch: expected {value}, got {data.get(key)}", data)
                        return False
                
                # Store the created link ID for update/delete tests
                self.created_link_id = data.get("id")
                
                self.log_test("Create Link", True, "Successfully created Twitter link", data)
                return True
            else:
                self.log_test("Create Link", False, f"HTTP {response.status_code}", response.text)
                return False
                
        except Exception as e:
            self.log_test("Create Link", False, f"Connection error: {str(e)}")
            return False
    
    def test_update_link(self):
        """Test PUT /api/links/{id} - Update social link"""
        if not self.created_link_id:
            self.log_test("Update Link", False, "No link ID available for update test")
            return False
        
        try:
            update_data = {
                "title": "X (Twitter)",
                "url": "https://x.com/furina_official"
            }
            
            response = self.session.put(
                f"{BACKEND_URL}/links/{self.created_link_id}",
                json=update_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate updated fields
                if data.get("title") != update_data["title"]:
                    self.log_test("Update Link", False, f"Title not updated: expected {update_data['title']}, got {data.get('title')}", data)
                    return False
                
                if data.get("url") != update_data["url"]:
                    self.log_test("Update Link", False, f"URL not updated: expected {update_data['url']}, got {data.get('url')}", data)
                    return False
                
                # Ensure other fields remain unchanged
                if data.get("icon_type") != "twitter" or data.get("order") != 6:
                    self.log_test("Update Link", False, "Unchanged fields were modified", data)
                    return False
                
                self.log_test("Update Link", True, "Successfully updated link title and URL", data)
                return True
            else:
                self.log_test("Update Link", False, f"HTTP {response.status_code}", response.text)
                return False
                
        except Exception as e:
            self.log_test("Update Link", False, f"Connection error: {str(e)}")
            return False
    
    def test_delete_link(self):
        """Test DELETE /api/links/{id} - Delete social link"""
        if not self.created_link_id:
            self.log_test("Delete Link", False, "No link ID available for delete test")
            return False
        
        try:
            response = self.session.delete(f"{BACKEND_URL}/links/{self.created_link_id}")
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get("message") == "Link deleted successfully":
                    # Verify link is actually deleted
                    verify_response = self.session.get(f"{BACKEND_URL}/links")
                    if verify_response.status_code == 200:
                        links = verify_response.json()
                        deleted_link_exists = any(link.get("id") == self.created_link_id for link in links)
                        
                        if deleted_link_exists:
                            self.log_test("Delete Link", False, "Link still exists after deletion", data)
                            return False
                        else:
                            self.log_test("Delete Link", True, "Successfully deleted link and verified removal", data)
                            return True
                    else:
                        self.log_test("Delete Link", False, "Could not verify deletion", data)
                        return False
                else:
                    self.log_test("Delete Link", False, f"Unexpected response message: {data.get('message')}", data)
                    return False
            else:
                self.log_test("Delete Link", False, f"HTTP {response.status_code}", response.text)
                return False
                
        except Exception as e:
            self.log_test("Delete Link", False, f"Connection error: {str(e)}")
            return False
    
    def test_error_handling(self):
        """Test error handling for invalid link IDs"""
        try:
            # Test invalid link ID format (Note: No GET endpoint for individual links exists)
            invalid_ids = ["invalid_id", "123", ""]
            
            for invalid_id in invalid_ids:
                # Test PUT with invalid ID
                response = self.session.put(
                    f"{BACKEND_URL}/links/{invalid_id}",
                    json={"title": "Test"},
                    headers={"Content-Type": "application/json"}
                )
                if response.status_code != 400:
                    self.log_test("Error Handling", False, f"Invalid ID '{invalid_id}' PUT should return 400, got {response.status_code}")
                    return False
                
                # Test DELETE with invalid ID
                response = self.session.delete(f"{BACKEND_URL}/links/{invalid_id}")
                if response.status_code != 400:
                    self.log_test("Error Handling", False, f"Invalid ID '{invalid_id}' DELETE should return 400, got {response.status_code}")
                    return False
            
            # Test with non-existent but valid ObjectId format
            valid_but_nonexistent_id = "507f1f77bcf86cd799439011"
            
            # Test PUT with non-existent ID
            response = self.session.put(
                f"{BACKEND_URL}/links/{valid_but_nonexistent_id}",
                json={"title": "Test"},
                headers={"Content-Type": "application/json"}
            )
            if response.status_code != 404:
                self.log_test("Error Handling", False, f"Non-existent ID PUT should return 404, got {response.status_code}")
                return False
            
            # Test DELETE with non-existent ID
            response = self.session.delete(f"{BACKEND_URL}/links/{valid_but_nonexistent_id}")
            if response.status_code != 404:
                self.log_test("Error Handling", False, f"Non-existent ID DELETE should return 404, got {response.status_code}")
                return False
            
            self.log_test("Error Handling", True, "Proper error handling for invalid and non-existent link IDs")
            return True
            
        except Exception as e:
            self.log_test("Error Handling", False, f"Connection error: {str(e)}")
            return False
    
    def test_update_profile(self):
        """Test PUT /api/profile - Update bio profile"""
        try:
            # First get current profile
            get_response = self.session.get(f"{BACKEND_URL}/profile")
            if get_response.status_code != 200:
                self.log_test("Update Profile", False, "Could not get current profile for update test")
                return False
            
            original_profile = get_response.json()
            
            # Update profile
            update_data = {
                "name": "Furina (Updated)",
                "description": "Hydro Archon of Fontaine - Updated Description",
                "profile_image": "https://example.com/updated_image.png"
            }
            
            response = self.session.put(
                f"{BACKEND_URL}/profile",
                json=update_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate updated fields
                for key, value in update_data.items():
                    if data.get(key) != value:
                        self.log_test("Update Profile", False, f"Field {key} not updated: expected {value}, got {data.get(key)}", data)
                        return False
                
                # Restore original profile
                restore_response = self.session.put(
                    f"{BACKEND_URL}/profile",
                    json={
                        "name": original_profile["name"],
                        "description": original_profile["description"],
                        "profile_image": original_profile["profile_image"]
                    },
                    headers={"Content-Type": "application/json"}
                )
                
                if restore_response.status_code != 200:
                    self.log_test("Update Profile", False, "Could not restore original profile after test")
                    return False
                
                self.log_test("Update Profile", True, "Successfully updated and restored profile", data)
                return True
            else:
                self.log_test("Update Profile", False, f"HTTP {response.status_code}", response.text)
                return False
                
        except Exception as e:
            self.log_test("Update Profile", False, f"Connection error: {str(e)}")
            return False
    
    def run_all_tests(self):
        """Run all API tests in sequence"""
        print(f"🚀 Starting Furina Bio API Tests")
        print(f"Backend URL: {BACKEND_URL}")
        print("=" * 60)
        
        tests = [
            self.test_root_endpoint,
            self.test_get_profile,
            self.test_get_links,
            self.test_update_profile,
            self.test_create_link,
            self.test_update_link,
            self.test_delete_link,
            self.test_error_handling
        ]
        
        passed = 0
        total = len(tests)
        
        for test in tests:
            if test():
                passed += 1
            print()  # Add spacing between tests
        
        print("=" * 60)
        print(f"📊 Test Results: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 All tests passed!")
            return True
        else:
            print("⚠️  Some tests failed. Check details above.")
            return False
    
    def get_summary(self):
        """Get test summary"""
        passed = sum(1 for result in self.test_results if result["success"])
        total = len(self.test_results)
        
        return {
            "total_tests": total,
            "passed": passed,
            "failed": total - passed,
            "success_rate": (passed / total * 100) if total > 0 else 0,
            "results": self.test_results
        }

if __name__ == "__main__":
    tester = FurinaBioAPITester()
    success = tester.run_all_tests()
    
    # Print detailed summary
    summary = tester.get_summary()
    print(f"\n📋 Detailed Summary:")
    print(f"Success Rate: {summary['success_rate']:.1f}%")
    
    if not success:
        print("\n❌ Failed Tests:")
        for result in summary['results']:
            if not result['success']:
                print(f"  - {result['test']}: {result['details']}")
    
    sys.exit(0 if success else 1)