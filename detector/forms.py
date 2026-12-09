from django import forms
from .models import JobPosting
class JobAnalysisForm(forms.ModelForm):
 class Meta:
  model=JobPosting; fields=["title","company_name","job_type","description","requirements","salary","location","experience","education","contact_email","contact_phone","application_url"]
  widgets={
   "title":forms.TextInput(attrs={"class":"form-control","placeholder":"e.g. Python Developer Intern"}),"company_name":forms.TextInput(attrs={"class":"form-control","placeholder":"Company name"}),"job_type":forms.Select(attrs={"class":"form-select"}),
   "description":forms.Textarea(attrs={"class":"form-control","rows":7,"placeholder":"Paste the complete job or internship description..."}),"requirements":forms.Textarea(attrs={"class":"form-control","rows":4,"placeholder":"Skills, qualifications and requirements..."}),
   "salary":forms.TextInput(attrs={"class":"form-control","placeholder":"e.g. ₹15,000/month"}),"location":forms.TextInput(attrs={"class":"form-control","placeholder":"Ahmedabad / Remote"}),"experience":forms.TextInput(attrs={"class":"form-control","placeholder":"Fresher / 0-2 years"}),"education":forms.TextInput(attrs={"class":"form-control","placeholder":"BCA / MCA / Any Degree"}),
   "contact_email":forms.EmailInput(attrs={"class":"form-control","placeholder":"hr@company.com"}),"contact_phone":forms.TextInput(attrs={"class":"form-control","placeholder":"Contact number"}),"application_url":forms.URLInput(attrs={"class":"form-control","placeholder":"https://company.com/careers"})}
