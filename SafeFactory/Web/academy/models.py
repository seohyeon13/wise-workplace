import uuid
from django.conf import settings
from django.db import models

class Company(models.Model):
    """A workplace. Its manager chooses which accident types trainees study."""
    name=models.CharField(max_length=60)
    code=models.CharField(max_length=12,unique=True)  # invitation code for trainees
    types=models.JSONField(default=list)  # typeId values from book.json, at least two
    created=models.DateTimeField(auto_now_add=True)
    updated=models.DateTimeField(auto_now=True)

class Profile(models.Model):
    ROLES=[('','미지정'),('manager','안전 관리자'),('trainee','교육 대상자')]
    user=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    nickname=models.CharField(max_length=40,default='현장 점검자')
    role=models.CharField(max_length=10,choices=ROLES,default='',blank=True)
    company=models.ForeignKey(Company,null=True,blank=True,on_delete=models.SET_NULL,related_name='members')
    group=models.IntegerField(default=-1)
    papers=models.JSONField(default=list)  # remaining rows of a 4 x 6 assignment
    created=models.DateTimeField(auto_now_add=True)

class ExamPolicy(models.Model):
    """Legacy local selection for profiles created before company accounts."""
    types=models.JSONField(default=list)

class Course(models.Model):
    """Five random cases drawn from the company's types when a trainee starts.
    The types are copied so a later change by the manager affects only new courses."""
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    owner=models.ForeignKey(Profile,on_delete=models.CASCADE,related_name='courses')
    company=models.ForeignKey(Company,null=True,on_delete=models.SET_NULL,related_name='courses')
    types=models.JSONField(default=list)
    schedule=models.JSONField(default=list)
    started=models.DateTimeField(auto_now_add=True)
    finished=models.DateTimeField(null=True,blank=True)
    class Meta:
        ordering=['-started']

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
    # A full course paper uses a null slot. Older single-case results keep theirs.
    course=models.ForeignKey(Course,null=True,blank=True,on_delete=models.SET_NULL,related_name='rounds')
    slot=models.PositiveSmallIntegerField(null=True,blank=True)
    class Meta:
        ordering=['-updated']
        constraints=[models.UniqueConstraint(fields=['owner','external'],condition=~models.Q(external=''),name='unique_native_paper'),
                     models.UniqueConstraint(fields=['course','slot'],condition=models.Q(course__isnull=False),name='one_round_per_slot')]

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
