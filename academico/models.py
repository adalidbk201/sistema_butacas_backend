
from django.db import models
from django.db.models.functions import Now
from django.db.models import Q
from django.db.models.functions import Lower, Trim


class Persona(models.Model):
    id_persona = models.AutoField(primary_key=True)

    nro_documento = models.CharField(
        max_length=20,
    )

    nombres = models.CharField(
        max_length=255,
    )

    apellido_paterno = models.CharField(
        max_length=255,
    )

    apellido_materno = models.CharField(
        max_length=255,
    )

    fecha_nacimiento = models.DateField()

    celular = models.CharField(
        max_length=20,
    )

    correo = models.EmailField(
        max_length=254,
    )

    estado = models.CharField(
        max_length=30,
    )

    class Meta:
        db_table = '"academico"."psg_persona"'

        constraints = [
            models.UniqueConstraint(
                Trim("nro_documento"),
                name="uq_persona_nro_documento_trim",
            ),
        ]

    def __str__(self):
        return f"{self.nombres} {self.apellido_paterno}".strip()



class GradoAcademico(models.Model):
    id_grado_academico = models.AutoField(primary_key=True)

    nombre_grado = models.CharField(max_length=255)
    jerarquia = models.IntegerField()
    estado = models.CharField(max_length=30, null=True, blank=True)

    class Meta:
        db_table = '"academico"."psg_grado_academico"'

        constraints = [
            models.UniqueConstraint(
                Lower(Trim("nombre_grado")),
                name="uq_grado_academico_nombre",
            ),
            models.UniqueConstraint(
                fields=["jerarquia"],
                name="uq_grado_academico_jerarquia",
            ),
            models.CheckConstraint(
                condition=models.Q(jerarquia__gt=0),
                name="ck_grado_academico_jerarquia",
            ),
        ]

    def __str__(self):
        return self.nombre_grado or ""



class Programa(models.Model):
    id_programa = models.AutoField(primary_key=True)

    nombre = models.CharField(max_length=255)
    descripcion = models.TextField()
    estado = models.CharField(max_length=30)

    class Meta:
        db_table = '"academico"."psg_programa"'

        constraints = [
            models.UniqueConstraint(
                Lower(Trim("nombre")),
                name="uq_programa_nombre",
            ),
        ]

    def __str__(self):
        return self.nombre or ""





class PlanificacionPrograma(models.Model):
    id_planificacion_programa = models.AutoField(primary_key=True)

    programa = models.ForeignKey(
        Programa,
        on_delete=models.DO_NOTHING,
        db_column="id_programa",
        related_name="planificaciones",
        db_index=False,
    )

    gestion = models.IntegerField()

    fecha_inicio = models.DateField()

    fecha_fin = models.DateField()

    estado = models.CharField(
        max_length=30,
        choices=[
            ("ACTIVO", "ACTIVO"),
            ("INACTIVO", "INACTIVO"),
        ],
    )

    class Meta:
        db_table = '"academico"."psg_planificacion_programa"'

        constraints = [
            models.CheckConstraint(
                condition=models.Q(gestion__gte=1000, gestion__lte=9999),
                name="ck_planificacion_gestion",
            ),
            models.CheckConstraint(
                condition=models.Q(fecha_fin__gte=models.F("fecha_inicio")),
                name="ck_planificacion_fechas",
            ),
            models.CheckConstraint(
                condition=models.Q(estado__in=["ACTIVO", "INACTIVO"]),
                name="ck_planificacion_estado",
            ),
        ]

    def __str__(self):
        return f"{self.programa} - {self.gestion}"





class TituloIntermedio(models.Model):
    id_titulo_intermedio = models.AutoField(primary_key=True)

    nombre_titulo = models.CharField(
        max_length=255,
    )

    descripcion = models.TextField()

    estado = models.CharField(
        max_length=30,
        choices=[
            ("ACTIVO", "ACTIVO"),
            ("INACTIVO", "INACTIVO"),
        ],
    )

    class Meta:
        db_table = '"academico"."psg_titulo_intermedio"'

        constraints = [
            models.UniqueConstraint(
                Lower(Trim("nombre_titulo")),
                name="uq_titulo_intermedio_nombre",
            ),
            models.CheckConstraint(
                condition=~Q(nombre_titulo=""),
                name="ck_titulo_intermedio_nombre_no_vacio",
            ),
            models.CheckConstraint(
                condition=~Q(nombre_titulo__regex=r"^\s*$"),
                name="ck_titulo_intermedio_nombre_no_espacios",
            ),
            models.CheckConstraint(
                condition=~Q(descripcion=""),
                name="ck_titulo_intermedio_descripcion_no_vacia",
            ),
            models.CheckConstraint(
                condition=~Q(descripcion__regex=r"^\s*$"),
                name="ck_titulo_intermedio_descripcion_no_espacios",
            ),
            models.CheckConstraint(
                condition=Q(estado__in=["ACTIVO", "INACTIVO"]),
                name="ck_titulo_intermedio_estado",
            ),
        ]

    def __str__(self):
        return self.nombre_titulo or ""



class Titulado(models.Model):
    id_titulado = models.AutoField(primary_key=True)

    persona = models.ForeignKey(
        Persona,
        on_delete=models.DO_NOTHING,
        db_column="id_persona",
        related_name="titulados",
        db_index=False,
    )

    grado_academico = models.ForeignKey(
        GradoAcademico,
        on_delete=models.DO_NOTHING,
        db_column="id_grado_academico",
        related_name="titulados",
        db_index=False,
    )

    planificacion_programa = models.ForeignKey(
        PlanificacionPrograma,
        on_delete=models.DO_NOTHING,
        db_column="id_planificacion_programa",
        related_name="titulados",
        db_index=False,
    )

    titulo_intermedio = models.ForeignKey(
        TituloIntermedio,
        on_delete=models.DO_NOTHING,
        db_column="id_titulo_intermedio",
        related_name="titulados",
        null=True,
        blank=True,
        db_index=False,
    )

    nro_titulo = models.CharField(
        max_length=255,
    )
    fecha_emision = models.DateField()
    fecha_creacion = models.DateTimeField(
        db_default=Now(),
        null=True,
        blank=True,
    )
    id_usuario_registro = models.IntegerField()

    class Meta:
        db_table = '"academico"."psg_titulado"'

        constraints = [
            models.UniqueConstraint(
                Trim("nro_titulo"),
                name="uq_titulado_nro_titulo_trim",
            ),
        ]

    def __str__(self):
        return f"Titulado {self.id_titulado}"
