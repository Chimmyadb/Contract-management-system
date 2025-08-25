from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    role=models.CharField(max_length=50, choices=[
        ('admin', 'Admin'),('user', 'User')], default='user')
    
    class Meta:
        db_table = 'user'
        
    def __str__(self):
        return self.username
    

class Supervisor(models.Model):
    email = models.EmailField()
 
    class Meta:
        db_table = 'supervisor'
    def __str__(self):
        return self.email
    
class Contract(models.Model):
    title = models.CharField(max_length=200, unique=True)
    start_date = models.DateField()
    end_date = models.DateField()
    comment = models.TextField(blank=True, null=True)
    pdf_file = models.FileField(upload_to='contracts/') 
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='contracts')
    
    class Meta:
        db_table= 'contract'
    def __str__(self):
        return self.title
    
class Notification(models.Model):
    contract = models.ForeignKey(Contract, on_delete=models.CASCADE, related_name='notifications')
    recipientemail = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'notification'
    def __str__(self):
        return f'Notification for {self.contract.title} at {self.created_at}'

class Report(models.Model):
    contract = models.ForeignKey(Contract, on_delete=models.CASCADE, related_name='reports')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports')
    report_type = models.TextField()
    
    class Meta:
        db_table = 'report'
    def __str__(self):
        return f'Report for {self.contract.title} on {self.report_type}'