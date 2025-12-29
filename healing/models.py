from django.db import models


class AttendenceTemps(models.Model):
    id = models.BigAutoField(primary_key=True)
    event = models.ForeignKey('Events', models.DO_NOTHING)
    date = models.DateField()
    reg_no = models.ForeignKey('UserInfos', models.DO_NOTHING, db_column='reg_no', to_field='reg_no', blank=True, null=True)
    qr_url = models.CharField(max_length=255)
    added_at = models.DateTimeField()
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'attendence__temps'


class Attendences(models.Model):
    id = models.BigAutoField(primary_key=True)
    event = models.ForeignKey('Events', models.DO_NOTHING)
    date = models.DateField()
    reg_no = models.ForeignKey('UserInfos', models.DO_NOTHING, db_column='reg_no', to_field='reg_no')
    added_at = models.DateTimeField()
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'attendences'

# class Attendance(models.Model):
#     event = models.ForeignKey("Event", on_delete=models.CASCADE)
#     reg_no = models.CharField(max_length=255)
#     date = models.DateField()
#     added_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     class Meta:
#         db_table = "attendance"


class AuthGroup(models.Model):
    name = models.CharField(unique=True, max_length=150)

    class Meta:
        managed = False
        db_table = 'auth_group'


class AuthGroupPermissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    group = models.ForeignKey('AuthGroup', models.DO_NOTHING)
    permission = models.ForeignKey('AuthPermission', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_group_permissions'
        unique_together = (('group', 'permission'),)


class AuthPermission(models.Model):
    name = models.CharField(max_length=255)
    content_type = models.ForeignKey('DjangoContentType', models.DO_NOTHING)
    codename = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'auth_permission'
        unique_together = (('content_type', 'codename'),)


class AuthUser(models.Model):
    password = models.CharField(max_length=128)
    last_login = models.DateTimeField(blank=True, null=True)
    is_superuser = models.IntegerField()
    username = models.CharField(unique=True, max_length=150)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    email = models.CharField(max_length=254)
    is_staff = models.IntegerField()
    is_active = models.IntegerField()
    date_joined = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'auth_user'


class AuthUserGroups(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey('AuthUser', models.DO_NOTHING)
    group = models.ForeignKey('AuthGroup', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_user_groups'
        unique_together = (('user', 'group'),)


class AuthUserUserPermissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey('AuthUser', models.DO_NOTHING)
    permission = models.ForeignKey('AuthPermission', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_user_user_permissions'
        unique_together = (('user', 'permission'),)


class Branches(models.Model):
    id = models.BigAutoField(primary_key=True)
    branch = models.CharField(max_length=255)
    short = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=255)
    added_at = models.DateTimeField()
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'branches'


class Cache(models.Model):
    key = models.CharField(primary_key=True, max_length=255)
    value = models.TextField()
    expiration = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'cache'


class CacheLocks(models.Model):
    key = models.CharField(primary_key=True, max_length=255)
    owner = models.CharField(max_length=255)
    expiration = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'cache_locks'


class DjangoAdminLog(models.Model):
    action_time = models.DateTimeField()
    object_id = models.TextField(blank=True, null=True)
    object_repr = models.CharField(max_length=200)
    action_flag = models.PositiveSmallIntegerField()
    change_message = models.TextField()
    content_type = models.ForeignKey('DjangoContentType', models.DO_NOTHING, blank=True, null=True)
    user = models.ForeignKey('AuthUser', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'django_admin_log'


class DjangoContentType(models.Model):
    app_label = models.CharField(max_length=100)
    model = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'django_content_type'
        unique_together = (('app_label', 'model'),)


class DjangoMigrations(models.Model):
    id = models.BigAutoField(primary_key=True)
    app = models.CharField(max_length=255)
    name = models.CharField(max_length=255)
    applied = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_migrations'


class DjangoSession(models.Model):
    session_key = models.CharField(primary_key=True, max_length=40)
    session_data = models.TextField()
    expire_date = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_session'


class EventSchedules(models.Model):
    id = models.BigAutoField(primary_key=True)
    event = models.ForeignKey('Events', models.DO_NOTHING)
    date = models.DateField()
    status = models.CharField(max_length=255)
    added_at = models.DateTimeField()
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'event__schedules'


class EventUserLists(models.Model):
    id = models.BigAutoField(primary_key=True)
    event = models.ForeignKey('Events', models.DO_NOTHING)
    reg_no = models.ForeignKey('UserInfos', models.DO_NOTHING, db_column='reg_no', to_field='reg_no')
    added_at = models.DateTimeField()
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'event__user__lists'


class Events(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255)
    all = models.IntegerField()
    status = models.IntegerField()
    added_at = models.DateTimeField()
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'events'


class UserInfos(models.Model):
    id = models.BigAutoField(primary_key=True)
    sl = models.IntegerField(unique=True)
    qr_url = models.TextField(unique=True, blank=True, null=True)
    u_id = models.IntegerField(unique=True, blank=True, null=True)
    reg_no = models.CharField(unique=True, max_length=255)
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=255, blank=True, null=True)
    duplicate = models.IntegerField()
    gender = models.CharField(max_length=255)
    age = models.IntegerField(blank=True, null=True)
    dob = models.DateField(blank=True, null=True)
    occupation = models.CharField(max_length=255, blank=True, null=True)
    qt_status = models.CharField(max_length=255, db_comment='graduate/pro-master')
    quantum = models.IntegerField()
    quantier = models.IntegerField()
    ardentier = models.IntegerField()
    branch = models.ForeignKey('Branches', models.DO_NOTHING, db_column='branch', blank=True, null=True)
    job_status = models.IntegerField()
    psyche_certificate = models.IntegerField()
    sp = models.CharField(max_length=255, db_comment='Special Program')
    group = models.CharField(max_length=255, blank=True, null=True)
    call = models.CharField(max_length=255, blank=True, null=True)
    sms = models.IntegerField()
    color = models.CharField(max_length=255, blank=True, null=True, db_comment='red/green')
    barcode = models.IntegerField()
    new_barcode = models.CharField(max_length=255, blank=True, null=True)
    new_barcode_sl = models.CharField(max_length=255, blank=True, null=True)
    barcode_delivery = models.IntegerField()
    first_attend = models.DateField(blank=True, null=True)
    last_attend = models.DateField(blank=True, null=True)
    image = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=255)
    added_at = models.DateTimeField()
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'user__infos'
