class ApplicationError(Exception):
    """Error controlado de la aplicación."""


class AuthenticationError(ApplicationError):
    """Error durante la autenticación."""


class BusinessError(ApplicationError):
    """Regla de negocio incumplida."""
