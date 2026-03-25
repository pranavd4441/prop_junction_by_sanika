from django.db import models
from properties.models import Property

class RiskReport(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE)
    risk_score = models.IntegerField()
    risk_level = models.CharField(max_length=20)
    risk_factors = models.JSONField()
    recommended_documents = models.JSONField(null=True, blank=True)
    pdf_file = models.FileField(upload_to='reports/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"RiskReport - {self.property.village} ({self.property.survey_no})"