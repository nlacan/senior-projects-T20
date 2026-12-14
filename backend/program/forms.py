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

    #Prvent the user form selvce the same program twice
    def clean(self):
        cleaned_data = super().clean()

        first = cleaned_data.get("first")
        second = cleaned_data.get("second")

        if first and second and first == second:
            raise forms.ValidationError(
                "Please Selct two different programs."

            )
        return cleaned_data