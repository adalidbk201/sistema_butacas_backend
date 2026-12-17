
from rest_framework import serializers
from django.db.models.functions import Lower, Trim
from django.utils import timezone

from .models import (
    Persona,
    GradoAcademico,
    Programa,
    PlanificacionPrograma,
    TituloIntermedio,
    Titulado,
)


# ==========================================================
# PERSONA
# ==========================================================


class PersonaSerializer(serializers.ModelSerializer):

    nro_documento = serializers.CharField(
        max_length=20,
        trim_whitespace=False,
        validators=[],
    )

    class Meta:
        model = Persona
        fields = [
            "id_persona",
            "nro_documento",
            "nombres",
            "apellido_paterno",
            "apellido_materno",
            "fecha_nacimiento",
            "celular",
            "correo",
            "estado",
        ]
        read_only_fields = ["id_persona"]

    def validate_nro_documento(self, value):
        documento = value.strip()

        if not documento:
            raise serializers.ValidationError(
                "El número de documento no puede estar vacío."
            )

        existentes = (
            Persona.objects
            .annotate(
                documento_normalizado=Trim("nro_documento")
            )
            .filter(documento_normalizado=documento)
        )

        if self.instance:
            existentes = existentes.exclude(
                pk=self.instance.pk
            )

        if existentes.exists():
            raise serializers.ValidationError(
                "Ya existe una persona con ese número de documento."
            )

        return documento



# ==========================================================
# GRADO ACADEMICO
# ==========================================================


class GradoAcademicoSerializer(serializers.ModelSerializer):

    # Desactivamos el validador automático de unicidad de DRF.
    # La validación personalizada se realizará en validate_jerarquia().
    jerarquia = serializers.IntegerField(validators=[])

    class Meta:
        model = GradoAcademico
        fields = [
            "id_grado_academico",
            "nombre_grado",
            "jerarquia",
            "estado",
        ]
        read_only_fields = ["id_grado_academico"]

    def validate_nombre_grado(self, value):
        nombre = value.strip()

        if not nombre:
            raise serializers.ValidationError(
                "El nombre del grado académico es obligatorio."
            )

        nombre_normalizado = nombre.lower()

        existe = GradoAcademico.objects.annotate(
            nombre_normalizado=Lower(Trim("nombre_grado"))
        ).filter(
            nombre_normalizado=nombre_normalizado
        )

        if self.instance:
            existe = existe.exclude(pk=self.instance.pk)

        if existe.exists():
            raise serializers.ValidationError(
                "Ya existe un grado académico con ese nombre."
            )

        return nombre

    def validate_jerarquia(self, value):

        if value <= 0:
            raise serializers.ValidationError(
                "La jerarquía debe ser mayor que cero."
            )

        existe = GradoAcademico.objects.filter(
            jerarquia=value
        )

        if self.instance:
            existe = existe.exclude(pk=self.instance.pk)

        if existe.exists():
            raise serializers.ValidationError(
                "Ya existe un grado académico con esa jerarquía."
            )

        return value



# ==========================================================
# PROGRAMA
# ==========================================================

class ProgramaSerializer(serializers.ModelSerializer):

    # Desactivamos el validador automático de DRF.
    # La validación personalizada se realizará en validate_nombre().
    nombre = serializers.CharField(
        max_length=255,
        validators=[]
    )

    class Meta:
        model = Programa
        fields = [
            "id_programa",
            "nombre",
            "descripcion",
            "estado",
        ]
        read_only_fields = ["id_programa"]

    def validate_nombre(self, value):

        nombre = value.strip()

        if not nombre:
            raise serializers.ValidationError(
                "El nombre del programa es obligatorio."
            )

        nombre_normalizado = nombre.lower()

        existe = Programa.objects.annotate(
            nombre_normalizado=Lower(Trim("nombre"))
        ).filter(
            nombre_normalizado=nombre_normalizado
        )

        # Si estamos actualizando, excluimos el registro actual.
        if self.instance:
            existe = existe.exclude(pk=self.instance.pk)

        if existe.exists():
            raise serializers.ValidationError(
                "Ya existe un programa con ese nombre."
            )

        return nombre



# ==========================================================
# PLANIFICACION PROGRAMA
# ==========================================================


class PlanificacionProgramaSerializer(serializers.ModelSerializer):

    programa = ProgramaSerializer(read_only=True)

    id_programa = serializers.PrimaryKeyRelatedField(
        queryset=Programa.objects.all(),
        source="programa",
        write_only=True,
    )

    class Meta:
        model = PlanificacionPrograma
        fields = [
            "id_planificacion_programa",
            "programa",
            "id_programa",
            "gestion",
            "fecha_inicio",
            "fecha_fin",
            "estado",
        ]

    def validate_gestion(self, value):
        if not 1000 <= value <= 9999:
            raise serializers.ValidationError(
                "La gestión debe ser un año de cuatro dígitos."
            )

        return value

    def validate_estado(self, value):
        estados_permitidos = ["ACTIVO", "INACTIVO"]

        if value not in estados_permitidos:
            raise serializers.ValidationError(
                "El estado debe ser ACTIVO o INACTIVO."
            )

        return value

    def validate(self, attrs):
        fecha_inicio = attrs.get(
            "fecha_inicio",
            getattr(self.instance, "fecha_inicio", None),
        )

        fecha_fin = attrs.get(
            "fecha_fin",
            getattr(self.instance, "fecha_fin", None),
        )

        if fecha_inicio and fecha_fin and fecha_fin < fecha_inicio:
            raise serializers.ValidationError({
                "fecha_fin": (
                    "La fecha de fin debe ser igual o posterior "
                    "a la fecha de inicio."
                )
            })

        return attrs



# ==========================================================
# TITULO INTERMEDIO
# ==========================================================


class TituloIntermedioSerializer(serializers.ModelSerializer):

    nombre_titulo = serializers.CharField(
        max_length=255,
        validators=[],
    )

    descripcion = serializers.CharField(
        trim_whitespace=False,
    )

    class Meta:
        model = TituloIntermedio
        fields = [
            "id_titulo_intermedio",
            "nombre_titulo",
            "descripcion",
            "estado",
        ]
        read_only_fields = ["id_titulo_intermedio"]

    def validate_nombre_titulo(self, value):

        nombre = value.strip()

        if not nombre:
            raise serializers.ValidationError(
                "El nombre del título intermedio es obligatorio."
            )

        nombre_normalizado = nombre.lower()

        existe = TituloIntermedio.objects.annotate(
            nombre_normalizado=Lower(Trim("nombre_titulo"))
        ).filter(
            nombre_normalizado=nombre_normalizado
        )

        if self.instance:
            existe = existe.exclude(
                pk=self.instance.pk
            )

        if existe.exists():
            raise serializers.ValidationError(
                "Ya existe un título intermedio con ese nombre."
            )

        return nombre

    def validate_descripcion(self, value):

        descripcion = value.strip()

        if not descripcion:
            raise serializers.ValidationError(
                "La descripción del título intermedio es obligatoria."
            )

        return descripcion



# ==========================================================
# TITULADO
# ==========================================================

class TituladoSerializer(serializers.ModelSerializer):

    nro_titulo = serializers.CharField(
        max_length=255,
        trim_whitespace=False,
        validators=[],
    )

    persona = PersonaSerializer(read_only=True)

    id_persona = serializers.PrimaryKeyRelatedField(
        queryset=Persona.objects.all(),
        source="persona",
        write_only=True,
    )

    grado_academico = GradoAcademicoSerializer(read_only=True)

    id_grado_academico = serializers.PrimaryKeyRelatedField(
        queryset=GradoAcademico.objects.all(),
        source="grado_academico",
        write_only=True,
    )

    planificacion_programa = PlanificacionProgramaSerializer(
        read_only=True
    )

    id_planificacion_programa = serializers.PrimaryKeyRelatedField(
        queryset=PlanificacionPrograma.objects.all(),
        source="planificacion_programa",
        write_only=True,
    )

    titulo_intermedio = TituloIntermedioSerializer(read_only=True)

    id_titulo_intermedio = serializers.PrimaryKeyRelatedField(
        queryset=TituloIntermedio.objects.all(),
        source="titulo_intermedio",
        write_only=True,
        required=False,
        allow_null=True,
    )

    def validate_nro_titulo(self, value):

        nro_titulo = value.strip()

        if not nro_titulo:
            raise serializers.ValidationError(
                "El número de título no puede estar vacío."
            )

        existentes = (
            Titulado.objects
            .annotate(
                nro_titulo_normalizado=Trim("nro_titulo")
            )
            .filter(
                nro_titulo_normalizado=nro_titulo
            )
        )

        if self.instance:
            existentes = existentes.exclude(
                pk=self.instance.pk
            )

        if existentes.exists():
            raise serializers.ValidationError(
                "Ya existe un titulado con ese número de título."
            )

        return nro_titulo

    def validate_fecha_emision(self, value):
        if value < timezone.localdate():
            raise serializers.ValidationError(
                "La fecha de emisión no puede ser anterior a hoy."
            )

        return value

    class Meta:
        model = Titulado
        fields = [
            "id_titulado",
            "persona",
            "id_persona",
            "grado_academico",
            "id_grado_academico",
            "planificacion_programa",
            "id_planificacion_programa",
            "titulo_intermedio",
            "id_titulo_intermedio",
            "nro_titulo",
            "fecha_emision",
            "fecha_creacion",
            "id_usuario_registro",
        ]
        read_only_fields = [
            "id_titulado",
            "fecha_creacion",
            "id_usuario_registro",
        ]
