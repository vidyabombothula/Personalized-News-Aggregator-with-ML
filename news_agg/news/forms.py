
from django import forms
from .models import UserPreference, Category
class PreferenceForm(forms.ModelForm):
    categories = forms.ModelMultipleChoiceField(
        queryset=Category.objects.all(), required=False,
        widget=forms.CheckboxSelectMultiple
    )
    class Meta:
        model = UserPreference
        fields = ['categories', 'keywords']
