from pydantic import BaseModel, EmailStr, Field, model_validator


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    rol: str
    nombre_completo: str


class CambioPasswordRequest(BaseModel):
    password_actual: str = Field(min_length=1, max_length=128)
    password_nueva: str = Field(min_length=8, max_length=128)
    password_confirmacion: str = Field(min_length=8, max_length=128)

    @model_validator(mode="after")
    def validar_confirmacion(self):
        if self.password_nueva != self.password_confirmacion:
            raise ValueError("La nueva contraseña y su confirmación no coinciden.")
        return self


class ReautenticacionRequest(BaseModel):
    password_actual: str = Field(min_length=1, max_length=128)
