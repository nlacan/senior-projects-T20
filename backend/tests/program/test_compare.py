from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from program.models import StudyAbroadProgram



class ProgramCompareTest(APITestCase):

    #create temporary data for testing
    def setUp(self):
        self.compareURL = reverse("programCompare")

        self.user = get_user_model().objects.create_user(
            email = "comparetest@example.com",
            password ="TestPassword123!"
        )
        self.program1 = StudyAbroadProgram.objects.create(
            title ="Japan Exchange" ,
            host_country ="Japan",
            host_city = "Tokyo",
            term = "Fall",
            tuition_cost = 10000,
            description= "Engineering exchange program."
        )
        self.program2= StudyAbroadProgram.objects.create(
            title = "Germany Exchange",
            host_country = "Germany",
            host_city = "Berlin",
            term ="Spring",
            tuition_cost = 8000,
            description= "Engineering exchange program."
        )
        self.client.force_authenticate(user=self.user)

    #testing comparing two valid programs
    def test_compare_programs(self):
        response = self.client.get(self.compareURL,{
            "first": self.program1.id,
            "second": self.program2.id
        })

        self.assertEqual(response.status_code,200)
        self.assertEqual(
            response.data["first_program"]["id"],
            self.program1.id
        )
        self.assertEqual(
            response.data["second_program"]["id"],
            self.program2.id
        )

    #test only when opne program is missing 
    def test_missing_program(self):
        response = self.client.get(self.compareURL,{
            "first": self.program1.id,
        })

        self.assertEqual(response.status_code,400)

    #Test invaild program IDs
    def test_invalid_program_id(self):
        response = self.client.get(self.compareURL,{
            "first" : "invalid",
            "second" :self.program2.id
        })
        
        self.assertEqual(response.status_code, 400)

    #Test comparing the smae program
    def test_same_program(self):
        response = self.client.get(self.compareURL,{
            "first": self.program1.id,
            "second": self.program1.id
        })
       
        self.assertEqual(response.status_code, 400)
    #nonexistent programs 
    def test_nonexistent_program(self):
        response = self.client.get(self.compareURL,{
            "first": self.program1.id,
            "second": 99999
        })
        
        self.assertEqual(response.status_code, 404)

    ##test access without loggin at all 
    def test_unauthenticated_user(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.compareURL, {
            "first": self.program1.id,
            "second": self.program2.id
        })
        
        self.assertIn(response.status_code, [401, 403])