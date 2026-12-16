
import re

import jwt

from django.conf import settings
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed

from jwt import PyJWKClient
from jwt.exceptions import PyJWTError, PyJWKClientError


# ==========================================================
# CONFIGURACIÓN DE KEYCLOAK
# ==========================================================

KEYCLOAK_ISSUER = (
    "https://dev-keycloak.posgradoupea.edu.bo/realms/team-psg"
)

KEYCLOAK_JWKS_URL = (
    "https://dev-keycloak.posgradoupea.edu.bo/"
    "realms/team-psg/protocol/openid-connect/certs"
)

KEYCLOAK_CLIENT_ID = "butacas"

ALGORITHM = "RS256"


# ==========================================================
# CLIENTE JWKS
# ==========================================================

# Mantiene las claves públicas en caché durante 5 minutos.
# El tiempo de espera de conexión es de 5 segundos.

jwks_client = PyJWKClient(
    KEYCLOAK_JWKS_URL,
    cache_jwk_set=True,
    lifespan=300,
    timeout=5,
)


# ==========================================================
# REPRESENTACIÓN DEL USUARIO AUTENTICADO
# ==========================================================

class KeycloakUser:

    def __init__(self, claims, id_usuario):
        self.id = id_usuario
        self.pk = id_usuario

        self.username = claims.get("preferred_username")
        self.name = claims.get("name")

        self.claims = claims

    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False


# ==========================================================
# AUTENTICACIÓN JWT DE KEYCLOAK
# ==========================================================

class KeycloakJWTAuthentication(BaseAuthentication):

    def authenticate(self, request):

        authorization = get_authorization_header(request).split()

        # No se intenta autenticar si no existe encabezado.
        if not authorization:
            return None

        # El formato esperado es:
        # Authorization: Bearer <token>

        if len(authorization) != 2:
            raise AuthenticationFailed(
                "El encabezado de autenticación no es válido."
            )

        if authorization[0].lower() != b"bearer":
            raise AuthenticationFailed(
                "El esquema de autenticación debe ser Bearer."
            )

        try:
            token = authorization[1].decode("utf-8")

        except UnicodeDecodeError:
            raise AuthenticationFailed(
                "El token de autenticación no tiene un formato válido."
            )

        try:
            # --------------------------------------------------
            # 1. Comprobar el algoritmo declarado en el token
            # --------------------------------------------------

            header = jwt.get_unverified_header(token)

            if header.get("alg") != ALGORITHM:
                raise AuthenticationFailed(
                    "El algoritmo del token no está permitido."
                )

            # --------------------------------------------------
            # 2. Obtener la clave pública correspondiente al kid
            # --------------------------------------------------

            signing_key = jwks_client.get_signing_key_from_jwt(token)

            # --------------------------------------------------
            # 3. Verificar firma y claims del token
            # --------------------------------------------------

            claims = jwt.decode(
                token,
                signing_key.key,
                algorithms=[ALGORITHM],
                issuer=KEYCLOAK_ISSUER,
                leeway=30,
                options={
                    "verify_signature": True,
                    "verify_exp": True,
                    "verify_iss": True,
                    "verify_aud": False,
                    "require": [
                        "iss",
                        "exp",
                        "sub",
                        "azp",
                    ],
                },
            )

        except (PyJWTError, PyJWKClientError, ValueError, TypeError):
            raise AuthenticationFailed(
                "El token es inválido, ha expirado o no pudo verificarse."
            )

        # ------------------------------------------------------
        # 4. Comprobar el cliente autorizado
        # ------------------------------------------------------

        if claims.get("azp") != KEYCLOAK_CLIENT_ID:
            raise AuthenticationFailed(
                "El token no pertenece al cliente autorizado."
            )

        # ------------------------------------------------------
        # 5. Extraer el identificador numérico de sub
        # ------------------------------------------------------

        sub = claims.get("sub")

        if not isinstance(sub, str):
            raise AuthenticationFailed(
                "El identificador del usuario no es válido."
            )

        identificador = sub.rsplit(":", 1)[-1]

        if not re.fullmatch(r"[0-9]+", identificador):
            raise AuthenticationFailed(
                "El identificador numérico de Keycloak no es válido."
            )

        id_usuario = int(identificador)

        # PostgreSQL IntegerField utiliza un entero de 32 bits.
        if not 1 <= id_usuario <= 2147483647:
            raise AuthenticationFailed(
                "El identificador del usuario está fuera del rango permitido."
            )

        # ------------------------------------------------------
        # 6. Construir el usuario autenticado
        # ------------------------------------------------------

        user = KeycloakUser(
            claims=claims,
            id_usuario=id_usuario,
        )

        return user, token

    def authenticate_header(self, request):
        return "Bearer"
