from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Profile

class UserRegistrationForm(UserCreationForm):
    role = forms.ChoiceField(choices=CustomUser.ROLE_CHOICES, required=True)

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = UserCreationForm.Meta.fields + ('email', 'role', 'phone')

class UserLoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)
    remember_me = forms.BooleanField(required=False, initial=True)

class ProfileForm(forms.ModelForm):
    GRADUATION_CHOICES = [
        ('', 'Select Graduation Status'),
        ('B.Tech', 'B.Tech / B.E.'),
        ('M.Tech', 'M.Tech / M.E.'),
        ('B.Sc', 'B.Sc'),
        ('M.Sc', 'M.Sc'),
        ('Diploma', 'Diploma'),
        ('PhD', 'PhD'),
    ]

    SKILL_CHOICES = [
        ('Python', 'Python Developer'),
        ('Java', 'Java Developer'),
        ('CPP', 'C++ / C'),
        ('Web', 'Web Development (React/Node)'),
        ('Mobile', 'Mobile App Development (Flutter/React Native)'),
        ('ML', 'Machine Learning / AI'),
        ('DataScience', 'Data Science & Analysis'),
        ('AWS', 'Cloud Computing (AWS/Azure)'),
        ('DevOps', 'DevOps & Docker'),
        ('Cyber', 'Cybersecurity'),
        ('IoT', 'IoT & Embedded Systems'),
        ('Electrical', 'Electrical Engineering'),
        ('Mechanical', 'Mechanical / CAD'),
        ('Civil', 'Civil Engineering'),
        ('Blockchain', 'Blockchain Development'),
    ]

    graduation = forms.ChoiceField(choices=GRADUATION_CHOICES, required=False)
    skills = forms.MultipleChoiceField(
        choices=SKILL_CHOICES, 
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'skills-grid'})
    )

    class Meta:
        model = Profile
        exclude = ['user', 'cert1_verified', 'cert2_verified', 'cert3_verified']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
            'organization_info': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe your college, academic focus, or educational details...'}),
            'certifications': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super(ProfileForm, self).__init__(*args, **kwargs)
        
        # Load multiple skills into the form field
        if self.instance and self.instance.skills:
            self.fields['skills'].initial = self.instance.skills.split(', ')

        if user and user.role == 'INVESTOR':
            for field in ['company']:
                if field not in self.fields: continue
            # graduation and skills are for engineers
        elif user and user.role == 'ENGINEER':
            if 'company' in self.fields:
                del self.fields['company']
        
        # Ensure only engineers see graduation/skills
        if user and user.role != 'ENGINEER':
            if 'graduation' in self.fields: del self.fields['graduation']
            if 'skills' in self.fields: del self.fields['skills']

    def save(self, commit=True):
        instance = super(ProfileForm, self).save(commit=False)
        # Save multiple skills as a comma-separated string
        skills_list = self.cleaned_data.get('skills')
        if skills_list:
            instance.skills = ', '.join(skills_list)
        else:
            instance.skills = ""
            
        # Auto-verify certificates if an image is present
        instance.cert1_verified = bool(instance.cert_image1)
        instance.cert2_verified = bool(instance.cert_image2)
        instance.cert3_verified = bool(instance.cert_image3)
        
        if commit:
            instance.save()
        return instance
