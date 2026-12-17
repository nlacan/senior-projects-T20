# This file contains unit tests for FR-9, the Django program
# comparison feature. These tests verify that users can compare
# two study abroad programs, handle invalid selections, and
# identify matching, different, and missing program attributes.
# It also tests user authentication, template inheritance,
# and the reusable layout with its back navigation button.

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.test import TestCase
from django.template.loader import render_to_string
from program.models import StudyAbroadProgram

class ProgramComparePageTest(TestCase):

    #create temporary data for testing
    def setUp(self):
        self.compareURL = reverse("programComparePage")

        self.user = get_user_model().objects.create_user(
            email="comparetest@example.com",
            password= "TestPassword123!",
            first_name ="Student"
        )

        self.program1 = StudyAbroadProgram.objects.create(
            title= "Japan Exchange",
            host_country ="Japan",
            host_city ="Tokyo",
            term="Fall",
            tuition_cost =10000,
            description ="Engineering excahnge program."
        )

        self.program2 = StudyAbroadProgram.objects.create(
            title= "Germany Exchange",
            host_country ="Germany",
            host_city ="Berlin",
            term="Spring",
            tuition_cost =None,
            description ="Engineering excahnge program."
        )

        self.client.force_login(self.user)

        #Test thjat the Django comparsion page loads
    def test_page_loads(self):
        response = self.client.get(self.compareURL)

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            "program/compare_programs.html"
        )
        self.assertTemplateUsed(response, "layout.html")
        #Test comparing two vaildin g programs
    def test_compare_programs(self):
        response = self.client.get(self.compareURL, {
            "first": self.program1.id,
            "second": self.program2.id
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Japan Exchange")
        self.assertContains(response, "Germany Exchange")
        self.assertContains(response, "Tokyo")
        self.assertContains(response, "Berlin")
        self.assertEqual(len(response.context["rows"]),6)
    
    #test when program is missing

    def test_missing_program(self):
        response = self.client.get(self.compareURL,{
            "first": self.program1.id
        })

        self.assertFalse(response.context["form"].is_valid())
        self.assertFalse(response.context["rows"])
    #Test invalid program
    def test_invalid_program_id(self):
        response = self.client.get(self.compareURL,{
          "first":"invalid",
          "second": self.program2.id  
        })
        self.assertFalse(response.context["form"].is_valid())
        self.assertFalse(response.context["rows"])

    #test the same program 
    def test_same_program(self):  
        response = self.client.get(self.compareURL, { 
        "first": self.program1.id,
        "second": self.program1.id
        })

        self.assertFalse(response.context["form"].is_valid())
        self.assertFalse(response.context["rows"])

        #test different and matching atts
    def test_comparison_highlighting(self):
        response = self.client.get(self.compareURL, {
            "first": self.program1.id,
            "second": self.program2.id
        })

        rows ={
            row["label"]: row["comparison"]
            for row in response.context["rows"]
        }
        self.assertEqual(rows["Country"],"different")
        self.assertEqual(rows["Description"], "matching")
        self.assertEqual(rows["Tuition Cost"], "missing")

        self.assertContains(response, "Not available")
        
    # Test access without logging in
    def test_unauthenticated_user(self):
        self.client.logout()

        response = self.client.get(self.compareURL)
        self.assertEqual(response.status_code, 302)

    #test the reusable Django layout
    def test_shared_layout(self):
        html = render_to_string("layout.html", {
            "user": self.user,
            # "back_url": self.compareURL,
            "back_label": "Dashboard"

        })

        self.assertIn("Student", html)
        self.assertIn("back-button", html)
        self.assertIn("Dashboard", html)
        # self.assertIn(self.compareURL, html)