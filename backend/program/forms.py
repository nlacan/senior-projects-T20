# Handles program selection and validation for FR-9.
from django import forms
from .models import StudyAbroadProgram

class ProgramComparisonForm(forms.Form):

    first= forms.ModelChoiceField(
        queryset= StudyAbroadProgram.objects.order_by("title"),
        label ="First Program",
        empty_label= "Select a Program"
    )

    second = forms.ModelChoiceField(
        queryset=StudyAbroadProgram.objects.order_by("title"),
        label="Second Program",
        empty_label="Select a program"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        programs = StudyAbroadProgram.objects.order_by("title")
        self.fields["first"].queryset = programs
        self.fields["second"].queryset = programs
        
    #Prevent the user from selecting the same program twice
    def clean(self):
        cleaned_data = super().clean()

        first = cleaned_data.get("first")
        second = cleaned_data.get("second")

        if first and second and first == second:
            raise forms.ValidationError(
                "Please select two different programs."

            )
        return cleaned_data