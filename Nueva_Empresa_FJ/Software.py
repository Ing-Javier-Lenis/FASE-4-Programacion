
"""UNAD - Programación 213023 - Fase 4 - Software FJ (versión corregida)."""
from abc import ABC, abstractmethod
from datetime import datetime
import logging
import math
from pathlib import Path

# ==========================================================
# CONFIGURACIÓN DEL ARCHIVO DE REGISTRO (LOG)
# Compatible con Python, Jupyter y Google Colab
# ==========================================================
try:
    BASE_DIR = Path(__file__).resolve().parent
except NameError:
    BASE_DIR = Path.cwd()

RUTA_LOG = BASE_DIR / "software_fj.log"

logger = logging.getLogger("SoftwareFJ")
if not logger.handlers:
    handler = logging.FileHandler(RUTA_LOG, encoding="utf-8")
    handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    )
    logger.addHandler(handler)

logger.setLevel(logging.INFO)
logger.propagate = False


# ==========================================================
# EXCEPCIONES PERSONALIZADAS
# ==========================================================
class ErrorSistema(Exception):
    """Excepción base del sistema."""


class DatosInvalidosError(ErrorSistema):
    """Datos que no cumplen las reglas de validación."""


class ElementoNoEncontradoError(ErrorSistema):
    """Elemento inexistente o no registrado."""


class OperacionNoPermitidaError(ErrorSistema):
    """Operación incompatible con el estado actual."""


class ServicioNoDisponibleError(ErrorSistema):
    """Servicio que no está disponible."""


# ==========================================================
# VALIDACIÓN DE NÚMEROS
# ==========================================================
def numero_finito(valor, etiqueta="El valor", permitir_cero=False):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise DatosInvalidosError(
            f"{etiqueta} debe ser numérico y no booleano."
        )

    if not math.isfinite(valor):
        raise DatosInvalidosError(
            f"{etiqueta} debe ser un número finito."
        )

    if valor < 0 or (valor == 0 and not permitir_cero):
        raise DatosInvalidosError(
            f"{etiqueta} debe ser mayor que cero."
        )

    return float(valor)


def validar_costo(valor):
    if (
        isinstance(valor, bool)
        or not isinstance(valor, (int, float))
        or not math.isfinite(valor)
        or valor <= 0
    ):
        raise DatosInvalidosError(
            "El costo calculado debe ser positivo y finito."
        )

    return float(valor)


def validar_porcentaje(valor, etiqueta):
    if (
        isinstance(valor, bool)
        or not isinstance(valor, (int, float))
        or not math.isfinite(valor)
    ):
        raise DatosInvalidosError(
            f"{etiqueta} debe ser numérico y finito."
        )

    if not 0 <= valor <= 100:
        raise DatosInvalidosError(
            f"{etiqueta} debe estar entre 0 y 100."
        )

    return float(valor)


# ==========================================================
# ENTIDAD ABSTRACTA
# ==========================================================
class Entidad(ABC):
    def __init__(self, identificador):
        if identificador is None or not str(identificador).strip():
            raise DatosInvalidosError(
                "El identificador es obligatorio."
            )

        self._id = str(identificador).strip()
        self.fecha_creacion = datetime.now()

    @property
    def id(self):
        return self._id

    @abstractmethod
    def obtener_informacion(self):
        pass


# ==========================================================
# CLIENTES
# ==========================================================
class Cliente(Entidad):
    def __init__(self, identificador, nombre, correo, telefono):
        super().__init__(identificador)
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        if not isinstance(valor, str) or len(valor.strip()) < 2:
            raise DatosInvalidosError(
                "El nombre debe contener al menos 2 caracteres."
            )

        self._nombre = valor.strip()

    @property
    def correo(self):
        return self._correo

    @correo.setter
    def correo(self, valor):
        if not isinstance(valor, str):
            raise DatosInvalidosError(
                "El correo debe ser texto."
            )

        correo = valor.strip().lower()
        partes = correo.split("@")

        if (
            len(partes) != 2
            or not partes[0]
            or "." not in partes[1]
            or partes[1].startswith(".")
            or partes[1].endswith(".")
        ):
            raise DatosInvalidosError(
                "El correo electrónico no tiene un formato válido."
            )

        self._correo = correo

    @property
    def telefono(self):
        return self._telefono

    @telefono.setter
    def telefono(self, valor):
        if not isinstance(valor, (str, int)) or isinstance(valor, bool):
            raise DatosInvalidosError(
                "El teléfono debe ingresarse como texto o entero."
            )

        limpio = str(valor).replace(" ", "").replace("-", "")

        if not limpio.isdigit() or not 7 <= len(limpio) <= 15:
            raise DatosInvalidosError(
                "El teléfono debe contener entre 7 y 15 dígitos."
            )

        self._telefono = limpio

    def obtener_informacion(self):
        return (
            f"Cliente {self.id}: {self.nombre} | "
            f"{self.correo} | {self.telefono}"
        )


# ==========================================================
# SERVICIOS ABSTRACTOS
# ==========================================================
class Servicio(Entidad, ABC):
    def __init__(self, identificador, nombre, tarifa, disponible=True):
        super().__init__(identificador)

        self.tarifa = numero_finito(tarifa, "La tarifa")

        if not isinstance(disponible, bool):
            raise DatosInvalidosError(
                "La disponibilidad debe ser True o False."
            )

        self.nombre = nombre
        self.disponible = disponible

    def validar_disponibilidad(self):
        if not self.disponible:
            raise ServicioNoDisponibleError(
                f"El servicio '{self.nombre}' no está disponible."
            )

    @abstractmethod
    def calcular_costo(self, cantidad, *opciones):
        pass

    @abstractmethod
    def describir(self):
        pass

    def obtener_informacion(self):
        return (
            f"{self.id} - {self.describir()} - "
            f"Tarifa: ${self.tarifa:,.0f} COP"
        )


# ==========================================================
# SERVICIO: RESERVA DE SALA
# ==========================================================
class ReservaSala(Servicio):
    def __init__(self, identificador, tarifa_hora, capacidad):
        super().__init__(
            identificador,
            "Reserva de sala",
            tarifa_hora
        )

        if (
            isinstance(capacidad, bool)
            or not isinstance(capacidad, int)
            or capacidad <= 0
        ):
            raise DatosInvalidosError(
                "La capacidad debe ser un entero positivo."
            )

        self.capacidad = capacidad

    def calcular_costo(self, horas, *opciones):
        self.validar_disponibilidad()
        horas = numero_finito(horas, "Las horas")

        personas = opciones[0] if opciones else 1

        if (
            isinstance(personas, bool)
            or not isinstance(personas, int)
            or personas <= 0
            or personas > self.capacidad
        ):
            raise DatosInvalidosError(
                "La cantidad de personas excede la capacidad."
            )

        return validar_costo(self.tarifa * horas)

    def describir(self):
        return (
            f"Reserva de sala "
            f"(capacidad: {self.capacidad} personas)"
        )


# ==========================================================
# SERVICIO: ALQUILER DE EQUIPOS
# ==========================================================
class AlquilerEquipo(Servicio):
    def __init__(self, identificador, tarifa_dia, tipo_equipo):
        super().__init__(
            identificador,
            "Alquiler de equipos",
            tarifa_dia
        )

        if not isinstance(tipo_equipo, str) or not tipo_equipo.strip():
            raise DatosInvalidosError(
                "Debe especificar el tipo de equipo."
            )

        self.tipo_equipo = tipo_equipo.strip()

    def calcular_costo(self, dias, *opciones):
        self.validar_disponibilidad()

        if (
            isinstance(dias, bool)
            or not isinstance(dias, int)
            or dias <= 0
        ):
            raise DatosInvalidosError(
                "Los días deben ser un entero positivo."
            )

        cantidad = opciones[0] if opciones else 1

        if (
            isinstance(cantidad, bool)
            or not isinstance(cantidad, int)
            or cantidad <= 0
        ):
            raise DatosInvalidosError(
                "La cantidad de equipos debe ser positiva."
            )

        return validar_costo(
            self.tarifa * dias * cantidad
        )

    def describir(self):
        return f"Alquiler de equipos: {self.tipo_equipo}"


# ==========================================================
# SERVICIO: ASESORÍA ESPECIALIZADA
# ==========================================================
class AsesoriaEspecializada(Servicio):
    def __init__(self, identificador, tarifa_sesion, especialidad):
        super().__init__(
            identificador,
            "Asesoría especializada",
            tarifa_sesion
        )

        if not isinstance(especialidad, str) or not especialidad.strip():
            raise DatosInvalidosError(
                "Debe indicar la especialidad de la asesoría."
            )

        self.especialidad = especialidad.strip()

    def calcular_costo(self, sesiones, *opciones):
        self.validar_disponibilidad()

        if (
            isinstance(sesiones, bool)
            or not isinstance(sesiones, int)
            or sesiones <= 0
        ):
            raise DatosInvalidosError(
                "Las sesiones deben ser un entero positivo."
            )

        return validar_costo(
            self.tarifa * sesiones
        )

    def describir(self):
        return f"Asesoría especializada en {self.especialidad}"


# ==========================================================
# RESERVAS
# ==========================================================
class Reserva(Entidad):
    ESTADOS = (
        "PENDIENTE",
        "CONFIRMADA",
        "CANCELADA",
        "PROCESADA"
    )

    def __init__(
        self,
        identificador,
        cliente,
        servicio,
        duracion,
        detalle=None
    ):
        super().__init__(identificador)

        if not isinstance(cliente, Cliente):
            raise DatosInvalidosError(
                "La reserva requiere un objeto Cliente válido."
            )

        if not isinstance(servicio, Servicio):
            raise DatosInvalidosError(
                "La reserva requiere un objeto Servicio válido."
            )

        if (
            isinstance(duracion, bool)
            or not isinstance(duracion, (int, float))
            or not math.isfinite(duracion)
            or duracion <= 0
        ):
            raise DatosInvalidosError(
                "La duración debe ser positiva, numérica y finita."
            )

        self.cliente = cliente
        self.servicio = servicio
        self.duracion = duracion
        self.detalle = detalle
        self.estado = "PENDIENTE"
        self.costo = 0.0

    def confirmar(self):
        if self.estado != "PENDIENTE":
            raise OperacionNoPermitidaError(
                "Solo se pueden confirmar reservas pendientes."
            )

        self.servicio.validar_disponibilidad()
        self.estado = "CONFIRMADA"

        logger.info(
            "Reserva %s confirmada para cliente %s.",
            self.id,
            self.cliente.id
        )

    def cancelar(self):
        if self.estado not in ("PENDIENTE", "CONFIRMADA"):
            raise OperacionNoPermitidaError(
                "La reserva no se puede cancelar en su estado actual."
            )

        self.estado = "CANCELADA"
        logger.info("Reserva %s cancelada.", self.id)

    def procesar(self, *opciones):
        if self.estado != "CONFIRMADA":
            raise OperacionNoPermitidaError(
                "La reserva debe estar confirmada antes de procesarse."
            )

        try:
            costo_temporal = self.servicio.calcular_costo(
                self.duracion,
                *opciones
            )

            costo_temporal = validar_costo(costo_temporal)

        except (
            DatosInvalidosError,
            ServicioNoDisponibleError,
            TypeError,
            ValueError,
            OverflowError
        ) as error:

            logger.exception(
                "Error al procesar reserva %s.",
                self.id
            )

            raise ErrorSistema(
                "No fue posible calcular un costo válido para la reserva."
            ) from error

        else:
            # Guardar solamente después de validar el costo.
            self.costo = costo_temporal
            self.estado = "PROCESADA"

            logger.info(
                "Reserva %s procesada. Costo: %.2f COP.",
                self.id,
                self.costo
            )

            return self.costo

        finally:
            logger.info(
                "Finalizó intento de procesamiento de reserva %s.",
                self.id
            )

    def obtener_informacion(self):
        return (
            f"Reserva {self.id} | "
            f"Cliente: {self.cliente.nombre} | "
            f"Servicio: {self.servicio.nombre} | "
            f"Estado: {self.estado} | "
            f"Costo: ${self.costo:,.0f} COP"
        )


# ==========================================================
# ADMINISTRADOR DEL SISTEMA
# ==========================================================
class SistemaSoftwareFJ:
    def __init__(self):
        self.clientes = []
        self.servicios = []
        self.reservas = []

    def registrar_cliente(self, cliente):
        if not isinstance(cliente, Cliente):
            raise DatosInvalidosError(
                "Solo se pueden registrar objetos Cliente."
            )

        if any(c.id == cliente.id for c in self.clientes):
            raise DatosInvalidosError(
                "Ya existe un cliente con ese identificador."
            )

        self.clientes.append(cliente)

        logger.info(
            "Cliente registrado: %s.",
            cliente.id
        )

        return cliente

    def registrar_servicio(self, servicio):
        if not isinstance(servicio, Servicio):
            raise DatosInvalidosError(
                "Solo se pueden registrar objetos derivados de Servicio."
            )

        if any(s.id == servicio.id for s in self.servicios):
            raise DatosInvalidosError(
                "Ya existe un servicio con ese identificador."
            )

        self.servicios.append(servicio)

        logger.info(
            "Servicio registrado: %s.",
            servicio.id
        )

        return servicio

    def crear_reserva(self, reserva):
        if not isinstance(reserva, Reserva):
            raise DatosInvalidosError(
                "Solo se pueden registrar objetos Reserva."
            )

        if any(r.id == reserva.id for r in self.reservas):
            raise DatosInvalidosError(
                "Ya existe una reserva con ese identificador."
            )

        # Se comprueba que sea el objeto registrado,
        # no solamente que coincida su identificador.
        if not any(c is reserva.cliente for c in self.clientes):
            raise ElementoNoEncontradoError(
                "El objeto cliente no está registrado en el sistema."
            )

        if not any(s is reserva.servicio for s in self.servicios):
            raise ElementoNoEncontradoError(
                "El objeto servicio no está registrado en el sistema."
            )

        self.reservas.append(reserva)

        logger.info(
            "Reserva creada: %s.",
            reserva.id
        )

        return reserva

    def buscar_cliente(self, identificador):
        for cliente in self.clientes:
            if cliente.id == str(identificador):
                return cliente

        raise ElementoNoEncontradoError(
            f"No existe el cliente {identificador}."
        )

    def listar_reservas(self):
        return [
            reserva.obtener_informacion()
            for reserva in self.reservas
        ]


# ==========================================================
# CÁLCULO DE DESCUENTOS E IMPUESTOS
# ==========================================================
def calcular_total(servicio, cantidad, *argumentos):
    if not isinstance(servicio, Servicio):
        raise DatosInvalidosError(
            "Debe suministrar un objeto de tipo Servicio."
        )

    if len(argumentos) > 2:
        raise DatosInvalidosError(
            "Se recibieron demasiados parámetros."
        )

    descuento = argumentos[0] if len(argumentos) >= 1 else 0
    impuesto = argumentos[1] if len(argumentos) == 2 else 0

    descuento = validar_porcentaje(descuento, "Descuento")
    impuesto = validar_porcentaje(impuesto, "Impuesto")

    subtotal = validar_costo(
        servicio.calcular_costo(cantidad)
    )

    base = subtotal - (subtotal * descuento / 100)

    total = base + (base * impuesto / 100)

    return validar_costo(total)


# ==========================================================
# DEMOSTRACIÓN DEL SISTEMA
# ==========================================================
def ejecutar_demostracion():
    sistema = SistemaSoftwareFJ()

    print("\n=== SISTEMA INTEGRAL SOFTWARE FJ ===")

    # Registro de clientes
    cliente1 = sistema.registrar_cliente(
        Cliente(
            "C001",
            "Ana Mosquera",
            "ana@email.com",
            "3001234567"
        )
    )

    cliente2 = sistema.registrar_cliente(
        Cliente(
            "C002",
            "Carlos Rentería",
            "carlos@email.com",
            "3107654321"
        )
    )

    print("Clientes registrados:")
    print(cliente1.obtener_informacion())
    print(cliente2.obtener_informacion())

    # Registro de servicios
    sala = sistema.registrar_servicio(
        ReservaSala("S001", 50000, 20)
    )

    equipo = sistema.registrar_servicio(
        AlquilerEquipo("S002", 80000, "Video beam")
    )

    asesoria = sistema.registrar_servicio(
        AsesoriaEspecializada(
            "S003",
            120000,
            "Desarrollo de software"
        )
    )

    print("\nServicios registrados:")
    print(sala.describir())
    print(equipo.describir())
    print(asesoria.describir())

    # Creación de reserva
    reserva = sistema.crear_reserva(
        Reserva(
            "R001",
            cliente1,
            sala,
            3,
            "Reunión de equipo"
        )
    )

    reserva.confirmar()
    print("\nReserva confirmada:", reserva.id)

    costo = reserva.procesar(10)
    print(f"Reserva procesada. Costo: ${costo:,.0f} COP")

    # Cálculos de costos
    total_base = calcular_total(sala, 2)
    total_descuento = calcular_total(sala, 2, 10)
    total_impuesto = calcular_total(sala, 2, 10, 19)

    print("\n=== CÁLCULO DE COSTOS ===")
    print(f"Sin descuento: ${total_base:,.0f}")
    print(f"Con descuento: ${total_descuento:,.0f}")
    print(f"Con descuento e impuesto: ${total_impuesto:,.0f}")

    # Resumen
    print("\n=== RESUMEN DEL SISTEMA ===")

    for elemento in sistema.listar_reservas():
        print(elemento)

    print(
        f"Clientes: {len(sistema.clientes)} | "
        f"Servicios: {len(sistema.servicios)} | "
        f"Reservas: {len(sistema.reservas)}"
    )

    print("\nLog generado en:", RUTA_LOG)


# ==========================================================
# PUNTO DE ENTRADA
# ==========================================================
if __name__ == "__main__":
    try:
        ejecutar_demostracion()
    except Exception:
        logger.exception("Error inesperado en la ejecución principal.")
        print(
            "Se presentó un error inesperado. "
            "Consulte el archivo de log."
        )
