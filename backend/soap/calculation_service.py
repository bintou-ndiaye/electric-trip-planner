


from spyne import Application, rpc, ServiceBase, Float, Integer
from spyne import Iterable
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication


class TripCalculationService(ServiceBase):

    @rpc(Float, Float, Float, Float, _returns=Float)
    def calculate_trip_time(ctx, distance_km, autonomy_km,
                            average_speed_kmh, charging_time_min):
        """
        Calcule la durée estimée d'un trajet électrique.

        distance_km : distance totale en km
        autonomy_km : autonomie du véhicule en km
        average_speed_kmh : vitesse moyenne en km/h
        charging_time_min : durée d'une recharge en minutes
        """

        if distance_km <= 0 or autonomy_km <= 0 or average_speed_kmh <= 0:
            raise ValueError("Les valeurs doivent être positives.")

        # Nombre de recharges nécessaires pendant le trajet.
        charging_stops = max(0, int((distance_km - 1) // autonomy_km))

        driving_time_hours = distance_km / average_speed_kmh
        charging_time_hours = (
            charging_stops * charging_time_min / 60
        )

        total_time_hours = driving_time_hours + charging_time_hours

        return round(total_time_hours, 2)


application = Application(
    [TripCalculationService],
    tns="electric.trip.soap",
    in_protocol=Soap11(validator="lxml"),
    out_protocol=Soap11()
)

wsgi_application = WsgiApplication(application)
