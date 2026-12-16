
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError

from .models import (
    Persona,
    GradoAcademico,
    Programa,
    PlanificacionPrograma,
    TituloIntermedio,
    Titulado,
)

from .serializers import (
    PersonaSerializer,
    GradoAcademicoSerializer,
    ProgramaSerializer,
    PlanificacionProgramaSerializer,
    TituloIntermedioSerializer,
    TituladoSerializer,
)


# ==========================================================
# PERSONAS
# ==========================================================

class PersonaViewSet(viewsets.ModelViewSet):
    queryset = Persona.objects.all().order_by("id_persona")
    serializer_class = PersonaSerializer


# ==========================================================
# GRADOS ACADEMICOS
# ==========================================================

class GradoAcademicoViewSet(viewsets.ModelViewSet):
    queryset = GradoAcademico.objects.all().order_by(
        "jerarquia",
        "id_grado_academico",
    )
    serializer_class = GradoAcademicoSerializer


# ==========================================================
# PROGRAMAS
# ==========================================================

class ProgramaViewSet(viewsets.ModelViewSet):
    queryset = Programa.objects.all().order_by("id_programa")
    serializer_class = ProgramaSerializer


# ==========================================================
# PLANIFICACIONES DE PROGRAMAS
# ==========================================================

class PlanificacionProgramaViewSet(viewsets.ModelViewSet):
    queryset = (
        PlanificacionPrograma.objects
        .select_related("programa")
        .all()
        .order_by("-gestion", "id_planificacion_programa")
    )
    serializer_class = PlanificacionProgramaSerializer


# ==========================================================
# TITULOS INTERMEDIOS
# ==========================================================

class TituloIntermedioViewSet(viewsets.ModelViewSet):
    queryset = TituloIntermedio.objects.all().order_by(
        "id_titulo_intermedio"
    )
    serializer_class = TituloIntermedioSerializer


# ==========================================================
# TITULADOS
# ==========================================================
class TituladoViewSet(viewsets.ModelViewSet):

    queryset = (
        Titulado.objects
        .select_related(
            "persona",
            "grado_academico",
            "planificacion_programa",
            "planificacion_programa__programa",
            "titulo_intermedio",
        )
        .all()
        .order_by("id_titulado")
    )

    serializer_class = TituladoSerializer

    # Todas las operaciones de titulados requieren autenticación.
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):

        id_usuario = self.request.user.id

        if not id_usuario:
            raise ValidationError({
                "id_usuario_registro": (
                    "No se pudo identificar al usuario autenticado."
                )
            })

        serializer.save(
            id_usuario_registro=id_usuario
        )
