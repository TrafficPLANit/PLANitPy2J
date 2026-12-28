from planit import IdMapperType, GatewayUtils
from planit import BaseWrapper


class ConverterWrapper(BaseWrapper):
    """ Wrapper around a Java Converter class instance which in turn has more specific implementations for which
    we also provide wrapper classes, e.g. Network, Zoning, Intermodal etc.
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class ReaderWrapper(BaseWrapper):
    """ Wrapper around a Java Reader class instance which in turn has more specific implementations for which
    we also provide wrapper classes, e.g. NetworkReader, ZoningReader, IntermodalReader etc.
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)


class WriterWrapper(BaseWrapper):
    """ Wrapper around a Java Writer class instance which in turn has more specific implementations for which
    we also provide wrapper classes, e.g. NetworkWriter, ZoningWriter, IntermodalWriter etc.
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)

    ##########################################################


# Double derived wrappers
##########################################################


class IntermodalConverterWrapper(ConverterWrapper):
    """ Wrapper around the Java IntermodalConverter class instance
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class IntermodalReaderWrapper(ReaderWrapper):
    """ Wrapper around the Java IntermodalReader class instance, derived implementation are more specific,
    e.g. OsmIntermodalReaderWrapper
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class IntermodalWriterWrapper(WriterWrapper):
    """ Wrapper around the Java IntermodalWriter class instance, derived implementations are more specific,
    e.g. MatsimIntermodalWriterWrapper
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)

    def set_id_mapper_type(self, id_mapper_type: IdMapperType):
        self.setIdMapperType(GatewayUtils.to_java_enum(id_mapper_type))

    def get_id_mapper_type(self) -> IdMapperType:
        return IdMapperType.from_java(self.getIdMapperType())


class NetworkConverterWrapper(ConverterWrapper):
    """ Wrapper around the Java NetworkConverter class instance
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)

class NetworkReaderWrapper(ReaderWrapper):
    """ Wrapper around the Java NetworkReader class instance, derived implementations are more specific,
    e.g. PlanitNetworkReaderWrapper
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class NetworkWriterWrapper(WriterWrapper):
    """ Wrapper around the Java NetworkWriter class instance, derived implementations are more specific,
    e.g. MatsimNetworkWriterWrapper
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class ZoningConverterWrapper(ConverterWrapper):
    """ Wrapper around the Java ZoningConverter class instance
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class ZoningReaderWrapper(ReaderWrapper):
    """ Wrapper around the Java NetworkReader class instance, derived implementation are more specific,
    e.g. PlanitZoningReaderWrapper
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class ZoningWriterWrapper(WriterWrapper):
    """ Wrapper around the Java ZoningWriter class instance, derived implementations are more specific,
    e.g. TntpZoningWriterWrapper
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class DemandsReaderWrapper(ReaderWrapper):
    """ Wrapper around the Java DemandsReader class instance, derived implementation are more specific,
    e.g. TntpDemandsReaderWrapper
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class DemandsWriterWrapper(WriterWrapper):
    """ Wrapper around the Java DemandsWriter class instance, derived implementations are more specific,
    e.g. PlanitDemandsWriterWrapper
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class DiscreteDemandsConverterWrapper(ConverterWrapper):
    """ Wrapper around the Java DiscreteDemandsConverter class instance
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)


class DiscreteDemandsReaderWrapper(ReaderWrapper):
    """ Wrapper around the Java DiscreteDemandsReader class instance, derived implementations are more specific,
    e.g. ActivitySimDiscreteDemandsReaderWrapper
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)


class DiscreteDemandsWriterWrapper(WriterWrapper):
    """ Wrapper around the Java DiscreteDemandsWriter class instance, derived implementations are more specific,
    e.g. PlanitDiscreteDemandsWriterWrapper
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)


##########################################################
# Triple derived wrappers
##########################################################

class ActivitySimDiscreteDemandsReaderWrapper(DiscreteDemandsReaderWrapper):
    """ Wrapper around the Java ActivitySimDiscreteDemandsReader class, reading ActivitySim's outputs as PLANit
    discrete demands, its settings made from settings files only
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)


class MatsimDiscreteDemandsWriterWrapper(DiscreteDemandsWriterWrapper):
    """ Wrapper around the Java MatsimDiscreteDemandsWriter class, writing PLANit discrete demands as MATSim plans, its
    settings made from settings files only
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)


class MatsimIntermodalWriterWrapper(IntermodalWriterWrapper):
    """ Wrapper around the Java PlanitMatsimNetworkWriter class
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)


class MatsimNetworkWriterWrapper(NetworkWriterWrapper):
    """ Wrapper around the Java PlanitMatsimNetworkWriter class
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class OsmIntermodalReaderWrapper(IntermodalReaderWrapper):
    """ Wrapper around the Java OsmIntermodalReader class, its settings made from settings files only
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class OsmNetworkReaderWrapper(NetworkReaderWrapper):
    """ Wrapper around the Java OsmNetworkReader class, its settings made from settings files only
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class OtNetworkReaderWrapper(NetworkReaderWrapper):
    """ Wrapper around the Java OtNetworkReader class, reading an OmniTRANS ASCII export, its settings made from
    settings files only
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class OtZoningReaderWrapper(ZoningReaderWrapper):
    """ Wrapper around the Java OtZoningReader class, reading the zones of an OmniTRANS ASCII export, its settings made
    from settings files only
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class OtDemandsReaderWrapper(DemandsReaderWrapper):
    """ Wrapper around the Java OtDemandsReader class, reading one OmniTRANS matrix file per mode, its settings made
    from settings files only
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class OtIntermodalReaderWrapper(IntermodalReaderWrapper):
    """ Wrapper around the Java OtIntermodalReader class, reading the network and zones of an OmniTRANS ASCII export,
    its settings made from settings files only
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class GtfsIntermodalReaderWrapper(IntermodalReaderWrapper):
    """ Wrapper around the Java GtfsIntermodalReader class, reading the stops and services of a GTFS feed onto the
    network and zoning of a reference reader, its settings made from settings files only
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class PlanitIntermodalReaderWrapper(IntermodalReaderWrapper):
    """ Wrapper around the Java native format based PlanitIntermodalReader class
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)


class PlanitIntermodalWriterWrapper(IntermodalWriterWrapper):
    """ Wrapper around the Java native format based PlanitIntermodalWriter class
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)


class PlanitNetworkReaderWrapper(NetworkReaderWrapper):
    """ Wrapper around the Java native format based PlanitNetworkReader class
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class PlanitNetworkWriterWrapper(NetworkWriterWrapper):
    """ Wrapper around the Java native format based PlanitNetworkWriter class.
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class PlanitZoningWriterWrapper(ZoningWriterWrapper):
    """ Wrapper around the Java native format based PlanitZoningWriter class.
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class PlanitZoningReaderWrapper(ZoningReaderWrapper):
    """ Wrapper around the Java native format based PlanitNetworkReader class
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class PlanitDemandsReaderWrapper(DemandsReaderWrapper):
    """ Wrapper around the Java native format based PlanitDemandsReader class
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class PlanitDemandsWriterWrapper(DemandsWriterWrapper):
    """ Wrapper around the Java native format based PlanitDemandsWriter class
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class PlanitDiscreteDemandsReaderWrapper(DiscreteDemandsReaderWrapper):
    """ Wrapper around the Java native format based PlanitDiscreteDemandsReader class, its settings made from settings
    files only
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)


class PlanitDiscreteDemandsWriterWrapper(DiscreteDemandsWriterWrapper):
    """ Wrapper around the Java native format based PlanitDiscreteDemandsWriter class
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)


class TntpNetworkReaderWrapper(NetworkReaderWrapper):
    """ Wrapper around the Java native format based TntpNetworkReader class.
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)


class TntpZoningReaderWrapper(ZoningReaderWrapper):
    """ Wrapper around the Java native format based TntpZoningReader class.
    """

    def __init__(self, java_counterpart):
        super().__init__(java_counterpart)


class TntpDemandsReaderWrapper(DemandsReaderWrapper):
    """ Wrapper around the Java native format based TntpDemandsReader class
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)


class GeometryNetworkWriterWrapper(NetworkWriterWrapper):
    """ Wrapper around the Java native format based GeometryNetworkWriter class.
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)

class GeometryZoningReaderWrapper(ZoningReaderWrapper):
    """ Wrapper around the Java GeometryZoningReader class, reading OD zones from a GeoPackage or shape file, its
    settings made from settings files only
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)


class GeometryZoningWriterWrapper(ZoningWriterWrapper):
    """ Wrapper around the Shape file format based GeometryZoningWriter class.
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)


class GeometryIntermodalWriterWrapper(IntermodalWriterWrapper):
    """ Wrapper around the Geometry (GIS) based formats for persisting.
    """

    def __init__(self, java_counterpart) -> None:
        super().__init__(java_counterpart)
