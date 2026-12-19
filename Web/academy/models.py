import uuid
from django.conf import settings
from django.db import models

class Profile(models.Model):
    user=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    nickname=models.CharField(max_length=40,default='현장 점검자')
    group=models.IntegerField(default=-1)
    papers=models.JSONField(default=list)  # remaining rows of a 4 x 6 assignment
    created=models.DateTimeField(auto_now_add=True)

class ExamPolicy(models.Model):
    """One instructor selection for this local installation, across browser profiles."""
    types=models.JSONField(default=list)

class Assessment(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    owner=models.ForeignKey(Profile,on_delete=models.CASCADE,related_name='assessments')
    channel=models.CharField(max_length=8,choices=[('web','웹'),('ue','언리얼')],default='web')
    external=models.CharField(max_length=64,blank=True)
    practice=models.BooleanField(default=False)
    schedule=models.JSONField(default=list)
    types=models.JSONField(default=list)
    position=models.PositiveSmallIntegerField(default=0)
    # Movie, task, handover or finished.
    phase=models.CharField(max_length=16,default='movie')
    revision=models.PositiveIntegerField(default=0)
    started=models.DateTimeField(auto_now_add=True)
    updated=models.DateTimeField(auto_now=True)
    finished=models.DateTimeField(null=True,blank=True)
    class Meta:
        ordering=['-updated']
        constraints=[models.UniqueConstraint(fields=['owner','external'],condition=~models.Q(external=''),name='unique_native_paper')]

class Attempt(models.Model):
    assessment=models.ForeignKey(Assessment,on_delete=models.CASCADE,related_name='attempts')
    number=models.PositiveSmallIntegerField()
    ordinal=models.PositiveSmallIntegerField()
    mask=models.PositiveSmallIntegerField(default=0)
    heard=models.PositiveSmallIntegerField(default=0)
    inventory=models.JSONField(default=list)
    placed=models.JSONField(default=list)
    trail=models.JSONField(default=list)
    actions=models.PositiveIntegerField(default=0)
    order_errors=models.PositiveIntegerField(default=0)
    reason_errors=models.PositiveIntegerField(default=0)
    received=models.PositiveIntegerField(default=0)
    quiz=models.JSONField(default=dict)
    started=models.DateTimeField(auto_now_add=True)
    elapsed=models.PositiveIntegerField(default=0)
    closed=models.BooleanField(default=False)
    class Meta:
        ordering=['ordinal']
        constraints=[models.UniqueConstraint(fields=['assessment','ordinal'],name='unique_round')]
    @property
    def points(self):
        return max(0,10-self.actions-self.order_errors-self.reason_errors-self.received)

class Event(models.Model):
    attempt=models.ForeignKey(Attempt,on_delete=models.CASCADE,related_name='events')
    kind=models.CharField(max_length=24)
    bit=models.PositiveSmallIntegerField(default=0)
    label=models.CharField(max_length=220)
    result=models.CharField(max_length=20)
    detail=models.CharField(max_length=550,blank=True)
    at=models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=['id']

class Hint(models.Model):
    attempt=models.ForeignKey(Attempt,on_delete=models.CASCADE,related_name='hints')
    ticket=models.UUIDField(default=uuid.uuid4)
    question=models.CharField(max_length=500)
    answer=models.TextField()
    basis=models.CharField(max_length=250)
    source=models.CharField(max_length=16)
    context=models.CharField(max_length=80)
    delivered=models.BooleanField(default=False)
    charged=models.BooleanField(default=False)
    created=models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['attempt','ticket'],name='one_receipt')]
        ordering=['id']

class Report(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    assessment=models.OneToOneField(Assessment,on_delete=models.CASCADE,related_name='report')
    draft=models.JSONField(default=dict)
    answers=models.JSONField(default=dict)
    final=models.JSONField(default=dict)
    version=models.PositiveIntegerField(default=0)
    created=models.DateTimeField(auto_now_add=True)
    updated=models.DateTimeField(auto_now=True)

class Edition(models.Model):
    report=models.ForeignKey(Report,on_delete=models.CASCADE,related_name='editions')
    version=models.PositiveIntegerField()
    final=models.JSONField()
    issued=models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['report','version'],name='one_edition')]
