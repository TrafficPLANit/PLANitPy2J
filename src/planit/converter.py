from abc import abstractmethod
from enum import Enum
from typing import List, NoReturn, Optional, Union

from py4j import java_collections
from py4j.java_gateway import JavaObject

from planit import ConverterType, TntpNetworkReaderWrapper, GatewayUtils, ZoningReaderType, ZoningReaderWrapper, \
    PlanitZoningReaderWrapper, TntpZoningReaderWrapper, ZoningWriterType, ZoningWriterWrapper, \
    PlanitZoningWriterWrapper, DemandsReaderType, DemandsWriterType, PlanitDemandsReaderWrapper, \
    TntpDemandsReaderWrapper, PlanitDemandsWriterWrapper, DemandsReaderWrapper, DemandsWriterWrapper, \
    NetworkReaderWrapper, GeometryZoningReaderWrapper, GeometryZoningWriterWrapper, GeometryNetworkWriterWrapper
from planit import GatewayState
from planit import IntermodalConverterWrapper
from planit import IntermodalReaderType
from planit import IntermodalReaderWrapper
from planit import IntermodalWriterType
from planit import IntermodalWriterWrapper
from planit import MatsimDiscreteDemandsWriterWrapper
from planit import MatsimIntermodalWriterWrapper
from planit import MatsimNetworkWriterWrapper
from planit import NetworkReaderType
from planit import NetworkWriterType
from planit import NetworkWriterWrapper
from planit import OsmIntermodalReaderWrapper
from planit import GtfsIntermodalReaderWrapper
from planit import OsmNetworkReaderWrapper
from planit import PlanitIntermodalReaderWrapper
from planit import PlanitIntermodalWriterWrapper
from planit import PlanitNetworkReaderWrapper
from planit import PlanitNetworkWriterWrapper
from planit import GeometryIntermodalWriterWrapper
from planit import OtNetworkReaderWrapper
from planit import OtZoningReaderWrapper
from planit import OtDemandsReaderWrapper
from planit import OtIntermodalReaderWrapper
from planit import DiscreteDemandsReaderType
from planit import DiscreteDemandsWriterType
from planit import DiscreteDemandsConverterWrapper
from planit import DiscreteDemandsReaderWrapper
from planit import DiscreteDemandsWriterWrapper
from planit import ActivitySimDiscreteDemandsReaderWrapper
from planit import PlanitDiscreteDemandsReaderWrapper
from planit import PlanitDiscreteDemandsWriterWrapper


def _to_java_settings_sources(settings_files: Union[str, List[str]]) -> java_collections.JavaList:
    """ the Java settings sources read from settings files, in the same order
    :param settings_files: one settings file, or a list of at least one applied in order
    :return java list of settings sources
    """
    if isinstance(settings_files, str):
        settings_files = [settings_files]
    if not settings_files:
        raise ValueError("Settings files are given as one file or a list of at least one file")
    return GatewayUtils.to_java_list([
        GatewayUtils.get_package_jvm().org.goplanit.utils.settings.SettingsSource.ofFile(
            GatewayUtils.to_java_path(settings_file)) for settings_file in settings_files])


def _refuse_unsupported_type(reader_or_writer_type: Enum) -> NoReturn:
    """ refuse a reader or writer type the converter asked for does not make
    :param reader_or_writer_type: the type asked for, named with its enum, such as NetworkReaderType.OSM
    """
    raise ValueError(f"Unsupported reader or writer type {reader_or_writer_type}")


def _write_default_settings_file(java_default_settings: JavaObject, settings_file_path: str) -> None:
    """ write Java settings made on their defaults to a settings file, every key with its description
    :param java_default_settings: settings made on their defaults
    :param settings_file_path: the settings file to write
    """
    java_default_settings.writeToYamlFile(
        GatewayUtils.to_java_path(settings_file_path),
        GatewayUtils.get_package_jvm().org.goplanit.utils.settings.SettingsFileContentType.ALL_KEYS, True)


def _country_or_global(country: Optional[str]) -> str:
    """ the country given, or, when none is given, PLANit's name for no country in particular (CountryNames.GLOBAL),
    whose defaults are not those of any one country
    :param country: the country given, None for none
    :return the country to give the Java settings
    """
    return GatewayUtils.get_package_jvm().org.goplanit.utils.locale.CountryNames.GLOBAL if country is None else country


def _write_default_reader_settings_file(java_default_settings: JavaObject, settings_file_path: str,
                                        country: Optional[str]) -> None:
    """ write reader settings made on their defaults to a settings file, for a reader whose settings have no country
    :param java_default_settings: settings made on their defaults
    :param settings_file_path: the settings file to write
    :param country: only none, or the global one, is taken
    """
    if _country_or_global(country) != _country_or_global(None):
        raise ValueError(f"These reader settings have no country, {country} is not taken")
    _write_default_settings_file(java_default_settings, settings_file_path)


def _write_default_writer_settings_file(java_default_settings: JavaObject, settings_file_path: str,
                                        country: Optional[str]) -> None:
    """ write writer settings made on their defaults to a settings file, with the country given
    :param java_default_settings: settings made on their defaults
    :param settings_file_path: the settings file to write
    :param country: written as the key country of the file, the global one when none is given
    """
    java_default_settings.setCountry(_country_or_global(country))
    _write_default_settings_file(java_default_settings, settings_file_path)


class _ConverterBase():
    """ Base converter class on python side exposing the convert functionality
    """

    @abstractmethod
    def _create_java_converter(self, readerWrapper, writerWrapper):
        """ create java converter based on reader and writer wrapper provided in derived class implementation 
        :param readerWrapper: to use
        :param writerWrapper: to use
        :return created java converter
        """
        pass

    def convert(self, reader_wrapper, writer_wrapper):
        """ Each converter should be able to convert from a reader to a writer
        :param reader_wrapper: to use
        :param writer_wrapper: to use
        """

        # construct java converter and perform conversion
        self._create_java_converter(reader_wrapper, writer_wrapper).convert()


class NetworkConverter(_ConverterBase):
    """ Expose the options to create network reader and writers of supported types and perform conversion between them
    """

    def __init__(self):
        super().__init__()

    def _create_java_converter(self, reader_wrapper, writer_wrapper):
        """ create java network converter with reader and writer wrapper provided
        :param reader_wrapper: to use
        :param writer_wrapper: to use
        :return created java network converter
        """
        return GatewayUtils.get_package_jvm().org.goplanit.converter.network.NetworkConverterFactory.create(
            reader_wrapper.java, writer_wrapper.java)

    #####################################
    #     NETWORK READER FACTORY METHODS
    #####################################

    @staticmethod
    def __create_osm_network_reader(settings_files: Union[str, List[str]]) -> OsmNetworkReaderWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.osm.converter.network.settings. \
            OsmNetworkReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        java_network_reader = \
            GatewayUtils.get_package_jvm().org.goplanit.osm.converter.network.OsmNetworkReaderFactory.create(
                java_settings)
        return OsmNetworkReaderWrapper(java_network_reader)

    @staticmethod
    def __create_planit_network_reader(settings_files: Union[str, List[str]]) \
            -> PlanitNetworkReaderWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.io.converter.network. \
            PlanitNetworkReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return PlanitNetworkReaderWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.io.converter.network.PlanitNetworkReaderFactory.create(
                java_settings))

    @staticmethod
    def __create_tntp_network_reader(settings_files: Union[str, List[str]]) -> TntpNetworkReaderWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.tntp.converter.network. \
            TntpNetworkReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return TntpNetworkReaderWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.tntp.converter.network.TntpNetworkReaderFactory.create(
                java_settings))

    @staticmethod
    def __create_omnitrans_network_reader(settings_files: Union[str, List[str]]) -> OtNetworkReaderWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.ot.converter.network. \
            OtNetworkReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return OtNetworkReaderWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.ot.converter.network.OtNetworkReaderFactory.create(
                java_settings))

    #####################################
    #     NETWORK WRITER FACTORY METHODS
    #####################################

    @staticmethod
    def __create_planit_network_writer(settings_files: Union[str, List[str]]) \
            -> PlanitNetworkWriterWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.io.converter.network. \
            PlanitNetworkWriterSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return PlanitNetworkWriterWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.io.converter.network.PlanitNetworkWriterFactory.create(
                java_settings))

    @staticmethod
    def __create_geoio_network_writer(settings_files: Union[str, List[str]]) \
            -> GeometryNetworkWriterWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.geoio.converter.network. \
            GeometryNetworkWriterSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return GeometryNetworkWriterWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.geoio.converter.network.GeometryNetworkWriterFactory.create(
                java_settings))

    @staticmethod
    def __create_matsim_network_writer(settings_files: Union[str, List[str]]) \
            -> MatsimNetworkWriterWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.matsim.converter.network. \
            MatsimNetworkWriterSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return MatsimNetworkWriterWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.matsim.converter.network.MatsimNetworkWriterFactory.create(
                java_settings))

    def create_reader(self, network_reader_type: NetworkReaderType,
                      settings_files: Union[str, List[str]]) -> NetworkReaderWrapper:
        """ factory method to create a network reader compatible with this converter, made from settings files: the
        OSM, PLANit, TNTP and OmniTRANS readers
        :param network_reader_type: the type of reader to create
        :param settings_files: one settings file, or several applied in order, a later file winning; for OSM the
        country is the key country of the files
        :return the created reader
        """
        if network_reader_type == NetworkReaderType.OSM:
            return NetworkConverter.__create_osm_network_reader(settings_files)
        if network_reader_type == NetworkReaderType.PLANIT:
            return NetworkConverter.__create_planit_network_reader(settings_files)
        if network_reader_type == NetworkReaderType.TNTP:
            return NetworkConverter.__create_tntp_network_reader(settings_files)
        if network_reader_type == NetworkReaderType.OMNITRANS:
            return NetworkConverter.__create_omnitrans_network_reader(settings_files)
        _refuse_unsupported_type(network_reader_type)

    def create_writer(self, network_writer_type: NetworkWriterType,
                      settings_files: Union[str, List[str]]) -> NetworkWriterWrapper:
        """ factory method to create a network writer compatible with this converter, made from settings files: the
        PLANit, MATSim and GeoIO writers
        :param network_writer_type: the type of writer to create
        :param settings_files: one settings file, or several applied in order, a later file winning
        :return the created writer
        """
        if network_writer_type == NetworkWriterType.PLANIT:
            return NetworkConverter.__create_planit_network_writer(settings_files)
        if network_writer_type == NetworkWriterType.MATSIM:
            return NetworkConverter.__create_matsim_network_writer(settings_files)
        if network_writer_type == NetworkWriterType.GEOIO:
            return NetworkConverter.__create_geoio_network_writer(settings_files)
        _refuse_unsupported_type(network_writer_type)

    def write_default_settings_file(self, reader_or_writer_type: Union[NetworkReaderType, NetworkWriterType],
                                    settings_file_path: str, country: Optional[str] = None) -> None:
        """ write a settings file with every key at its default, with descriptions, to edit and give to
        create_reader or create_writer: for the OSM, PLANit, TNTP and OmniTRANS readers and the
        PLANit, MATSim and GeoIO writers. Keys without a default, such as the input source, are written commented out,
        to fill in
        :param reader_or_writer_type: the type of reader or writer whose settings to write
        :param settings_file_path: the settings file to write
        :param country: whose defaults to write, written as the key country of the file, the global ones when absent;
        a reader without a country takes none
        """
        if reader_or_writer_type == NetworkReaderType.OSM:
            _write_default_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.osm.converter.network.settings.
                OsmNetworkReaderSettings(_country_or_global(country)), settings_file_path)
        elif reader_or_writer_type == NetworkReaderType.PLANIT:
            _write_default_reader_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.io.converter.network.PlanitNetworkReaderSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == NetworkReaderType.TNTP:
            _write_default_reader_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.tntp.converter.network.TntpNetworkReaderSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == NetworkReaderType.OMNITRANS:
            _write_default_reader_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.ot.converter.network.OtNetworkReaderSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == NetworkWriterType.PLANIT:
            _write_default_writer_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.io.converter.network.PlanitNetworkWriterSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == NetworkWriterType.MATSIM:
            _write_default_writer_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.matsim.converter.network.MatsimNetworkWriterSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == NetworkWriterType.GEOIO:
            _write_default_writer_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.geoio.converter.network.GeometryNetworkWriterSettings(),
                settings_file_path, country)
        else:
            _refuse_unsupported_type(reader_or_writer_type)


class ZoningConverter(_ConverterBase):
    """ Expose the options to create zoning reader and writers of supported types and perform conversion between them
    """

    def __init__(self):
        super().__init__()

    def _create_java_converter(self, reader_wrapper, writer_wrapper):
        """ create java network converter with reader and writer wrapper provided
        :param reader_wrapper: to reader use
        :param writer_wrapper: to writer use
        :return created java network converter
        """
        return GatewayUtils.get_package_jvm().org.goplanit.converter.zoning.ZoningConverterFactory.create(
            reader_wrapper.java, writer_wrapper.java)

    #####################################
    #     ZONING READER FACTORY METHODS
    #####################################

    @staticmethod
    def __create_tntp_zoning_reader(settings_files: Union[str, List[str]],
                                    reference_reader: NetworkReaderWrapper) -> TntpZoningReaderWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.tntp.converter.zoning. \
            TntpZoningReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return TntpZoningReaderWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.tntp.converter.zoning.TntpZoningReaderFactory.create(
                java_settings, reference_reader.java))

    @staticmethod
    def __create_planit_zoning_reader(settings_files: Union[str, List[str]],
                                      reference_reader: NetworkReaderWrapper) -> PlanitZoningReaderWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.io.converter.zoning. \
            PlanitZoningReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return PlanitZoningReaderWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.io.converter.zoning.PlanitZoningReaderFactory.create(
                java_settings, reference_reader.java))

    @staticmethod
    def __create_omnitrans_zoning_reader(settings_files: Union[str, List[str]],
                                         reference_reader: NetworkReaderWrapper) -> OtZoningReaderWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.ot.converter.zoning. \
            OtZoningReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return OtZoningReaderWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.ot.converter.zoning.OtZoningReaderFactory.create(
                java_settings, reference_reader.java))

    @staticmethod
    def __create_geoio_zoning_reader(settings_files: Union[str, List[str]],
                                     reference_reader: Optional[NetworkReaderWrapper]) -> GeometryZoningReaderWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.geoio.converter.zoning. \
            GeometryZoningReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        java_factory = GatewayUtils.get_package_jvm().org.goplanit.geoio.converter.zoning.GeometryZoningReaderFactory
        # without a network reader, the zones are read on an empty network, as for zones that demands only refer to
        java_reader = java_factory.create(java_settings) if reference_reader is None \
            else java_factory.create(java_settings, reference_reader.java)
        return GeometryZoningReaderWrapper(java_reader)

    #####################################
    #     ZONING WRITER FACTORY METHODS
    #####################################

    @staticmethod
    def __create_geoio_zoning_writer(settings_files: Union[str, List[str]]) -> GeometryZoningWriterWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.geoio.converter.zoning. \
            GeometryZoningWriterSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return GeometryZoningWriterWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.geoio.converter.zoning.GeometryZoningWriterFactory.create(
                java_settings))

    @staticmethod
    def __create_planit_zoning_writer(settings_files: Union[str, List[str]]) -> PlanitZoningWriterWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.io.converter.zoning. \
            PlanitZoningWriterSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return PlanitZoningWriterWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.io.converter.zoning.PlanitZoningWriterFactory.create(
                java_settings))

    def create_reader(self, zoning_reader_type: ZoningReaderType, settings_files: Union[str, List[str]],
                      reference_reader: NetworkReaderWrapper = None) -> ZoningReaderWrapper:
        """ factory method to create a zoning reader compatible with this converter, made from settings files: the
        PLANit, TNTP, OmniTRANS and GeoIO (GIS) readers. The GeoIO reader reads OD zones from a GeoPackage or shape file

        :param zoning_reader_type: the type of reader to create
        :param settings_files: one settings file, or several applied in order, a later file winning
        :param reference_reader: the network reader whose network the zoning is read on; optional for the GeoIO reader
        only, which reads the zones on an empty network without one
        :return the created reader
        """
        if zoning_reader_type == ZoningReaderType.PLANIT:
            return ZoningConverter.__create_planit_zoning_reader(settings_files, reference_reader)
        if zoning_reader_type == ZoningReaderType.TNTP:
            return ZoningConverter.__create_tntp_zoning_reader(settings_files, reference_reader)
        if zoning_reader_type == ZoningReaderType.OMNITRANS:
            return ZoningConverter.__create_omnitrans_zoning_reader(settings_files, reference_reader)
        if zoning_reader_type == ZoningReaderType.GEOIO:
            return ZoningConverter.__create_geoio_zoning_reader(settings_files, reference_reader)
        _refuse_unsupported_type(zoning_reader_type)

    def create_writer(self, zoning_writer_type: ZoningWriterType,
                      settings_files: Union[str, List[str]]) -> ZoningWriterWrapper:
        """ factory method to create a zoning writer compatible with this converter, made from settings files: the
        PLANit and GeoIO writers, given the network the reader read when converting

        :param zoning_writer_type: the type of writer to create
        :param settings_files: one settings file, or several applied in order, a later file winning
        :return the created writer
        """
        if zoning_writer_type == ZoningWriterType.PLANIT:
            return ZoningConverter.__create_planit_zoning_writer(settings_files)
        if zoning_writer_type == ZoningWriterType.GEOIO:
            return ZoningConverter.__create_geoio_zoning_writer(settings_files)
        _refuse_unsupported_type(zoning_writer_type)

    def write_default_settings_file(self, reader_or_writer_type: Union[ZoningReaderType, ZoningWriterType],
                                    settings_file_path: str, country: Optional[str] = None) -> None:
        """ write a settings file with every key at its default, with descriptions, to edit and give to
        create_reader or create_writer: for the PLANit, TNTP, OmniTRANS and GeoIO readers and the PLANit
        and GeoIO writers. Keys without a default, such as the input source, are written commented out, to fill in

        :param reader_or_writer_type: the type of reader or writer whose settings to write
        :param settings_file_path: the settings file to write
        :param country: written as the key country of a writer's file, the global one when absent; a reader without a
        country takes none
        """
        if reader_or_writer_type == ZoningReaderType.PLANIT:
            _write_default_reader_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.io.converter.zoning.PlanitZoningReaderSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == ZoningReaderType.TNTP:
            _write_default_reader_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.tntp.converter.zoning.TntpZoningReaderSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == ZoningReaderType.OMNITRANS:
            _write_default_reader_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.ot.converter.zoning.OtZoningReaderSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == ZoningReaderType.GEOIO:
            _write_default_reader_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.geoio.converter.zoning.GeometryZoningReaderSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == ZoningWriterType.PLANIT:
            _write_default_writer_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.io.converter.zoning.PlanitZoningWriterSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == ZoningWriterType.GEOIO:
            _write_default_writer_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.geoio.converter.zoning.GeometryZoningWriterSettings(),
                settings_file_path, country)
        else:
            _refuse_unsupported_type(reader_or_writer_type)


class DemandsConverter(_ConverterBase):
    """ Expose the options to create demand reader and writers of supported types and perform conversion between them
    """

    def __init__(self):
        super().__init__()

    def _create_java_converter(self, reader_wrapper, writer_wrapper):
        """ create java network converter with reader and writer wrapper provided
        :param reader_wrapper: reader to use
        :param writer_wrapper: writer to use
        :return created java network converter
        """
        return GatewayUtils.get_package_jvm().org.goplanit.converter.demands.DemandsConverterFactory.create(
            reader_wrapper.java, writer_wrapper.java)

    #####################################
    #     DEMANDS READER FACTORY METHODS
    #####################################

    @staticmethod
    def __create_tntp_demands_reader(settings_files: Union[str, List[str]],
                                     reference_zoning_reader: ZoningReaderWrapper) \
            -> TntpDemandsReaderWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.tntp.converter.demands. \
            TntpDemandsReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return TntpDemandsReaderWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.tntp.converter.demands.TntpDemandsReaderFactory.create(
                java_settings, reference_zoning_reader.java))

    @staticmethod
    def __create_planit_demands_reader(settings_files: Union[str, List[str]],
                                       reference_zoning_reader: ZoningReaderWrapper) \
            -> PlanitDemandsReaderWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.io.converter.demands. \
            PlanitDemandsReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return PlanitDemandsReaderWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.io.converter.demands.PlanitDemandsReaderFactory.create(
                java_settings, reference_zoning_reader.java))

    @staticmethod
    def __create_omnitrans_demands_reader(settings_files: Union[str, List[str]],
                                          reference_zoning_reader: ZoningReaderWrapper) \
            -> OtDemandsReaderWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.ot.converter.demands. \
            OtDemandsReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return OtDemandsReaderWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.ot.converter.demands.OtDemandsReaderFactory.create(
                java_settings, reference_zoning_reader.java))

    #####################################
    #     DEMANDS WRITER FACTORY METHODS
    #####################################

    @staticmethod
    def __create_planit_demands_writer(settings_files: Union[str, List[str]]) \
            -> PlanitDemandsWriterWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.io.converter.demands. \
            PlanitDemandsWriterSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return PlanitDemandsWriterWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.io.converter.demands.PlanitDemandsWriterFactory.create(
                java_settings))

    def create_reader(self, demands_reader_type: DemandsReaderType, settings_files: Union[str, List[str]],
                      reference_zoning_reader: ZoningReaderWrapper = None) -> DemandsReaderWrapper:
        """ factory method to create a demands reader compatible with this converter, made from settings files: the
        PLANit, TNTP and OmniTRANS readers

        :param demands_reader_type: the type of reader to create
        :param settings_files: one settings file, or several applied in order, a later file winning
        :param reference_zoning_reader: the zoning reader related to these demands
        :return the created reader
        """
        if demands_reader_type == DemandsReaderType.PLANIT:
            return DemandsConverter.__create_planit_demands_reader(settings_files, reference_zoning_reader)
        if demands_reader_type == DemandsReaderType.TNTP:
            return DemandsConverter.__create_tntp_demands_reader(settings_files, reference_zoning_reader)
        if demands_reader_type == DemandsReaderType.OMNITRANS:
            return DemandsConverter.__create_omnitrans_demands_reader(
                settings_files, reference_zoning_reader)
        _refuse_unsupported_type(demands_reader_type)

    def create_writer(self, demands_writer_type: DemandsWriterType,
                      settings_files: Union[str, List[str]]) -> DemandsWriterWrapper:
        """ factory method to create a demands writer compatible with this converter, made from settings files: the
        PLANit writer, given the zoning the reader read when converting

        :param demands_writer_type: the type of writer to create
        :param settings_files: one settings file, or several applied in order, a later file winning
        :return the created writer
        """
        if demands_writer_type == DemandsWriterType.PLANIT:
            return DemandsConverter.__create_planit_demands_writer(settings_files)
        _refuse_unsupported_type(demands_writer_type)

    def write_default_settings_file(self, reader_or_writer_type: Union[DemandsReaderType, DemandsWriterType],
                                    settings_file_path: str, country: Optional[str] = None) -> None:
        """ write a settings file with every key at its default, with descriptions, to edit and give to
        create_reader or create_writer: for the PLANit, TNTP and OmniTRANS readers and the PLANit
        writer. Keys without a default, such as the input source, are written commented out, to fill in

        :param reader_or_writer_type: the type of reader or writer whose settings to write
        :param settings_file_path: the settings file to write
        :param country: written as the key country of a writer's file, the global one when absent; a reader without a
        country takes none
        """
        if reader_or_writer_type == DemandsReaderType.PLANIT:
            _write_default_reader_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.io.converter.demands.PlanitDemandsReaderSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == DemandsReaderType.TNTP:
            _write_default_reader_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.tntp.converter.demands.TntpDemandsReaderSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == DemandsReaderType.OMNITRANS:
            _write_default_reader_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.ot.converter.demands.OtDemandsReaderSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == DemandsWriterType.PLANIT:
            _write_default_writer_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.io.converter.demands.PlanitDemandsWriterSettings(),
                settings_file_path, country)
        else:
            _refuse_unsupported_type(reader_or_writer_type)


class DiscreteDemandsConverter(_ConverterBase):
    """ Expose the options to create discrete demands readers and writers of supported types, such as ActivitySim's
    reader and PLANit's and MATSim's writers, and perform conversion between them. The writer is given the zoning the
    reader read, and the network it is on, when converting
    """

    def __init__(self) -> None:
        super().__init__()

    def _create_java_converter(self, reader_wrapper, writer_wrapper) -> DiscreteDemandsConverterWrapper:
        """ create java discrete demands converter with reader and writer wrapper provided
        :param reader_wrapper: reader to use
        :param writer_wrapper: writer to use
        :return created java discrete demands converter
        """
        return DiscreteDemandsConverterWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.converter.demands.DiscreteDemandsConverterFactory.create(
                reader_wrapper.java, writer_wrapper.java))

    ##############################################
    #     DISCRETE DEMANDS READER FACTORY METHODS
    ##############################################

    @staticmethod
    def __create_activitysim_discrete_demands_reader(
            settings_files: Union[str, List[str]], reference_zoning_reader: Optional[ZoningReaderWrapper]) \
            -> ActivitySimDiscreteDemandsReaderWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.activitysim.converter.demands. \
            ActivitySimDemandsReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        if reference_zoning_reader is None:
            java_reader = GatewayUtils.get_package_jvm().org.goplanit.activitysim.converter.demands. \
                ActivitySimDiscreteDemandsReaderFactory.create(java_settings)
        else:
            java_reader = GatewayUtils.get_package_jvm().org.goplanit.activitysim.converter.demands. \
                ActivitySimDiscreteDemandsReaderFactory.create(java_settings, reference_zoning_reader.java)
        return ActivitySimDiscreteDemandsReaderWrapper(java_reader)

    @staticmethod
    def __create_planit_discrete_demands_reader(
            settings_files: Union[str, List[str]], reference_zoning_reader: Optional[ZoningReaderWrapper]) \
            -> PlanitDiscreteDemandsReaderWrapper:
        if reference_zoning_reader is None:
            raise ValueError("The PLANit discrete demands reader needs the PLANit zoning reader of the zoning the "
                             "demands are read onto")
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.io.converter.demands. \
            PlanitDiscreteDemandsReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        java_reader = GatewayUtils.get_package_jvm().org.goplanit.io.converter.demands. \
            PlanitDiscreteDemandsReaderFactory.create(java_settings, reference_zoning_reader.java)
        return PlanitDiscreteDemandsReaderWrapper(java_reader)

    ##############################################
    #     DISCRETE DEMANDS WRITER FACTORY METHODS
    ##############################################

    @staticmethod
    def __create_planit_discrete_demands_writer(settings_files: Union[str, List[str]]) \
            -> PlanitDiscreteDemandsWriterWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.io.converter.demands. \
            PlanitDiscreteDemandsWriterSettings.createFromYaml(_to_java_settings_sources(settings_files))
        java_writer = GatewayUtils.get_package_jvm().org.goplanit.io.converter.demands. \
            PlanitDiscreteDemandsWriterFactory.create(java_settings)
        return PlanitDiscreteDemandsWriterWrapper(java_writer)

    @staticmethod
    def __create_matsim_discrete_demands_writer(settings_files: Union[str, List[str]]) \
            -> MatsimDiscreteDemandsWriterWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.matsim.converter.demand. \
            MatsimDiscreteDemandsWriterSettings.createFromYaml(_to_java_settings_sources(settings_files))
        java_writer = GatewayUtils.get_package_jvm().org.goplanit.matsim.converter.demand. \
            MatsimDiscreteDemandsWriterFactory.create(java_settings)
        return MatsimDiscreteDemandsWriterWrapper(java_writer)

    def create_reader(self, discrete_demands_reader_type: DiscreteDemandsReaderType,
                      settings_files: Union[str, List[str]],
                      reference_zoning_reader: ZoningReaderWrapper = None) -> DiscreteDemandsReaderWrapper:
        """ factory method to create a discrete demands reader compatible with this converter, made from settings files:
        ActivitySim's reader or the PLANit reader. Given a zoning reader, the reader reads the zoning, and the network
        it is on, with it, as a demands reader does; without one, ActivitySim's reader reads those the PLANit reader
        settings files its files name. The PLANit reader always needs a PLANit zoning reader

        :param discrete_demands_reader_type: the type of reader to create
        :param settings_files: one settings file, or several applied in order, a later file winning
        :param reference_zoning_reader: the zoning reader related to these discrete demands, None for ActivitySim's
        reader to read the zoning its files name
        :return the created reader
        """
        if discrete_demands_reader_type == DiscreteDemandsReaderType.ACTIVITYSIM:
            return DiscreteDemandsConverter.__create_activitysim_discrete_demands_reader(
                settings_files, reference_zoning_reader)
        if discrete_demands_reader_type == DiscreteDemandsReaderType.PLANIT:
            return DiscreteDemandsConverter.__create_planit_discrete_demands_reader(
                settings_files, reference_zoning_reader)
        _refuse_unsupported_type(discrete_demands_reader_type)

    def create_writer(self, discrete_demands_writer_type: DiscreteDemandsWriterType,
                      settings_files: Union[str, List[str]]) -> DiscreteDemandsWriterWrapper:
        """ factory method to create a discrete demands writer compatible with this converter, made from settings files:
        the PLANit writer, or the MATSim writer writing MATSim plans, given the zoning the reader read, and the network
        it is on, when converting

        :param discrete_demands_writer_type: the type of writer to create
        :param settings_files: one settings file, or several applied in order, a later file winning
        :return the created writer
        """
        if discrete_demands_writer_type == DiscreteDemandsWriterType.PLANIT:
            return DiscreteDemandsConverter.__create_planit_discrete_demands_writer(settings_files)
        if discrete_demands_writer_type == DiscreteDemandsWriterType.MATSIM:
            return DiscreteDemandsConverter.__create_matsim_discrete_demands_writer(settings_files)
        _refuse_unsupported_type(discrete_demands_writer_type)

    def write_default_settings_file(self,
                                    reader_or_writer_type: Union[DiscreteDemandsReaderType, DiscreteDemandsWriterType],
                                    settings_file_path: str, country: Optional[str] = None) -> None:
        """ write a settings file with every key at its default, with descriptions, to edit and give to
        create_reader or create_writer: for ActivitySim's reader, the files of its network and
        zoning reader settings next to it, the PLANit reader, and the PLANit and MATSim writers. Keys without a default, such as the input source, are
        written commented out, to fill in

        :param reader_or_writer_type: the type of reader or writer whose settings to write
        :param settings_file_path: the settings file to write
        :param country: written as the key country of a writer's file, the global one when absent; a reader without a
        country takes none
        """
        if reader_or_writer_type == DiscreteDemandsReaderType.ACTIVITYSIM:
            _write_default_reader_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.activitysim.converter.demands.
                ActivitySimDemandsReaderSettings(), settings_file_path, country)
        elif reader_or_writer_type == DiscreteDemandsReaderType.PLANIT:
            _write_default_reader_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.io.converter.demands.
                PlanitDiscreteDemandsReaderSettings(), settings_file_path, country)
        elif reader_or_writer_type == DiscreteDemandsWriterType.PLANIT:
            _write_default_writer_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.io.converter.demands.PlanitDiscreteDemandsWriterSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == DiscreteDemandsWriterType.MATSIM:
            _write_default_writer_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.matsim.converter.demand.
                MatsimDiscreteDemandsWriterSettings(), settings_file_path, country)
        else:
            _refuse_unsupported_type(reader_or_writer_type)


class IntermodalConverter(_ConverterBase):
    """ Expose the options to create intermodal reader and writers of supported types and perform conversion between
    them
    """

    def __init__(self):
        super().__init__()

    def _create_java_converter(self, reader_wrapper, writer_wrapper) -> IntermodalConverterWrapper:
        """ create java intermodal converter with reader and writer wrapper provided
        :param reader_wrapper: the reader to use
        :param writer_wrapper: the writer to use
        :return created java intermodal converter
        """
        return IntermodalConverterWrapper(GatewayState.python_2_java_gateway.jvm.org.goplanit.converter.intermodal.
                                          IntermodalConverterFactory.create(reader_wrapper.java, writer_wrapper.java))

    def convert_with_services(self, reader_wrapper: IntermodalReaderWrapper, writer_wrapper: IntermodalWriterWrapper):
        """ Each intermodal converter is expected to be able to convert from a reader to a writer including services
        :param reader_wrapper: the reader to use
        :param writer_wrapper: the writer to use
        """

        # construct java converter and perform conversion
        self._create_java_converter(reader_wrapper, writer_wrapper).convert_with_services()

    #####################################
    #     READER FACTORY METHODS
    #####################################

    @staticmethod
    def __create_osm_intermodal_reader(settings_files: Union[str, List[str]]) -> OsmIntermodalReaderWrapper:
        java_settings = GatewayState.python_2_java_gateway.jvm.org.goplanit.osm.converter.intermodal. \
            OsmIntermodalReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        java_intermodal_reader = GatewayState.python_2_java_gateway.jvm.org.goplanit.osm.converter.intermodal. \
            OsmIntermodalReaderFactory.create(java_settings)
        return OsmIntermodalReaderWrapper(java_intermodal_reader)

    @staticmethod
    def __create_planit_intermodal_reader(settings_files: Union[str, List[str]]) \
            -> PlanitIntermodalReaderWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.io.converter.intermodal. \
            PlanitIntermodalReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return PlanitIntermodalReaderWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.io.converter.intermodal.PlanitIntermodalReaderFactory.create(
                java_settings))

    @staticmethod
    def __create_omnitrans_intermodal_reader(settings_files: Union[str, List[str]]) \
            -> OtIntermodalReaderWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.ot.converter.intermodal. \
            OtIntermodalReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return OtIntermodalReaderWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.ot.converter.intermodal.OtIntermodalReaderFactory.create(
                java_settings))

    @staticmethod
    def __create_gtfs_intermodal_reader(settings_files: Union[str, List[str]],
                                        reference_reader: IntermodalReaderWrapper) \
            -> GtfsIntermodalReaderWrapper:
        if not reference_reader:
            raise ValueError(
                "GTFS intermodal reader expects a reference reader to be able to construct network and zoning")
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.gtfs.converter.intermodal. \
            GtfsIntermodalReaderSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return GtfsIntermodalReaderWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.gtfs.converter.intermodal.GtfsIntermodalReaderFactory.create(
                java_settings, reference_reader.java))

    #####################################
    #     WRITER FACTORY METHODS
    #####################################

    @staticmethod
    def __create_planit_intermodal_writer(settings_files: Union[str, List[str]]) \
            -> PlanitIntermodalWriterWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.io.converter.intermodal. \
            PlanitIntermodalWriterSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return PlanitIntermodalWriterWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.io.converter.intermodal.PlanitIntermodalWriterFactory.create(
                java_settings))

    @staticmethod
    def __create_matsim_intermodal_writer(settings_files: Union[str, List[str]]) \
            -> MatsimIntermodalWriterWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.matsim.converter. \
            MatsimIntermodalWriterSettings.createFromYaml(_to_java_settings_sources(settings_files))
        return MatsimIntermodalWriterWrapper(
            GatewayUtils.get_package_jvm().org.goplanit.matsim.converter.MatsimIntermodalWriterFactory.create(
                java_settings))

    @staticmethod
    def __create_geoio_intermodal_writer(settings_files: Union[str, List[str]]) \
            -> GeometryIntermodalWriterWrapper:
        java_settings = GatewayUtils.get_package_jvm().org.goplanit.geoio.converter.intermodal. \
            GeometryIntermodalWriterSettings.createFromYaml(_to_java_settings_sources(settings_files))
        java_writer = GatewayUtils.get_package_jvm().org.goplanit.geoio.converter.intermodal. \
            GeometryIntermodalWriterFactory.create(java_settings)
        return GeometryIntermodalWriterWrapper(java_writer)

    def create_reader(self, intermodal_reader_type: IntermodalReaderType,
                      settings_files: Union[str, List[str]],
                      reference_reader: IntermodalReaderWrapper = None) -> IntermodalReaderWrapper:
        """ factory method to create an intermodal reader compatible with this converter, made from settings files: the
        OSM, PLANit, OmniTRANS and GTFS readers
        :param intermodal_reader_type: the type of reader to create
        :param settings_files: one settings file, or several applied in order, a later file winning; for OSM and GTFS
        the country is the key country of the files
        :param reference_reader: for the GTFS reader, the intermodal reader whose network and zoning the stops and
        services of the feed are read onto, such as an OSM reader
        :return the created reader
        """
        if intermodal_reader_type == IntermodalReaderType.OSM:
            return IntermodalConverter.__create_osm_intermodal_reader(settings_files)
        if intermodal_reader_type == IntermodalReaderType.PLANIT:
            return IntermodalConverter.__create_planit_intermodal_reader(settings_files)
        if intermodal_reader_type == IntermodalReaderType.OMNITRANS:
            return IntermodalConverter.__create_omnitrans_intermodal_reader(settings_files)
        if intermodal_reader_type == IntermodalReaderType.GTFS:
            return IntermodalConverter.__create_gtfs_intermodal_reader(settings_files, reference_reader)
        _refuse_unsupported_type(intermodal_reader_type)

    def create_writer(self, intermodal_writer_type: IntermodalWriterType,
                      settings_files: Union[str, List[str]]) -> IntermodalWriterWrapper:
        """ factory method to create an intermodal writer compatible with this converter, made from settings files: the
        PLANit, MATSim and GeoIO writers
        :param intermodal_writer_type: the type of writer to create
        :param settings_files: one settings file, or several applied in order, a later file winning
        :return the created writer
        """
        if intermodal_writer_type == IntermodalWriterType.PLANIT:
            return IntermodalConverter.__create_planit_intermodal_writer(settings_files)
        if intermodal_writer_type == IntermodalWriterType.MATSIM:
            return IntermodalConverter.__create_matsim_intermodal_writer(settings_files)
        if intermodal_writer_type == IntermodalWriterType.GEOIO:
            return IntermodalConverter.__create_geoio_intermodal_writer(settings_files)
        _refuse_unsupported_type(intermodal_writer_type)

    def write_default_settings_file(self, reader_or_writer_type: Union[IntermodalReaderType, IntermodalWriterType],
                                    settings_file_path: str, country: Optional[str] = None) -> None:
        """ write a settings file with every key at its default, with descriptions, to edit and give to
        create_reader or create_writer: for the OSM, PLANit, OmniTRANS and GTFS readers and the
        PLANit, MATSim and GeoIO writers. Keys without a default, such as the input source, are written commented out,
        to fill in
        :param reader_or_writer_type: the type of reader or writer whose settings to write
        :param settings_file_path: the settings file to write
        :param country: whose defaults to write, written as the key country of the file, the global ones when absent;
        a reader without a country takes none
        """
        if reader_or_writer_type == IntermodalReaderType.OSM:
            _write_default_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.osm.converter.intermodal.
                OsmIntermodalReaderSettings(_country_or_global(country)), settings_file_path)
        elif reader_or_writer_type == IntermodalReaderType.GTFS:
            _write_default_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.gtfs.converter.intermodal.GtfsIntermodalReaderSettings(
                    _country_or_global(country)), settings_file_path)
        elif reader_or_writer_type == IntermodalReaderType.PLANIT:
            _write_default_reader_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.io.converter.intermodal.PlanitIntermodalReaderSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == IntermodalReaderType.OMNITRANS:
            _write_default_reader_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.ot.converter.intermodal.OtIntermodalReaderSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == IntermodalWriterType.PLANIT:
            _write_default_writer_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.io.converter.intermodal.PlanitIntermodalWriterSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == IntermodalWriterType.MATSIM:
            _write_default_writer_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.matsim.converter.MatsimIntermodalWriterSettings(),
                settings_file_path, country)
        elif reader_or_writer_type == IntermodalWriterType.GEOIO:
            _write_default_writer_settings_file(
                GatewayUtils.get_package_jvm().org.goplanit.geoio.converter.intermodal.
                GeometryIntermodalWriterSettings(), settings_file_path, country)
        else:
            _refuse_unsupported_type(reader_or_writer_type)


class ConverterFactory:
    """ Access point for all things related to converting PLANit inputs via the PLANit predefined way of performing
    conversions (using a compatible reader and writer and providing them to the appropriate converter). For example
    one can convert an Open Street Map network to a PLANit network using this functionality.
    """

    def __init__(self):
        """ initialise the converter, requires gateway to be up and running, if not throw exception
        """

    @staticmethod
    def __create_network_converter() -> NetworkConverter:
        """ Factory method to create a network converter proxy that allows the user to create readers and writers and
        exposes a convert method that performs the actual conversion
        """
        return NetworkConverter()

    @staticmethod
    def __create_zoning_converter() -> ZoningConverter:
        """ Factory method to create a zoning converter proxy that allows the user to create readers and writers and
        exposes a convert method that performs the actual conversion
        """
        return ZoningConverter()

    @staticmethod
    def __create_intermodal_converter() -> IntermodalConverter:
        """ Factory method to create an intermodal converter proxy that allows the user to create readers and writers
        and exposes a convert method that performs the actual conversion
        """
        return IntermodalConverter()

    @staticmethod
    def __create_demands_converter() -> DemandsConverter:
        """ Factory method to create a demands converter proxy that allows the user to create readers and writers
        and exposes a convert method that performs the actual conversion
        """
        return DemandsConverter()

    @staticmethod
    def __create_discrete_demands_converter() -> DiscreteDemandsConverter:
        """ Factory method to create a discrete demands converter proxy that allows the user to create readers and
        writers and exposes a convert method that performs the actual conversion
        """
        return DiscreteDemandsConverter()

    def create(self, converter_type: ConverterType) -> _ConverterBase:
        """ factory method to create a converter of a given type
        :param converter_type: the convert type to create
        :param reader: to use in the converter
        :param writer: to use in the converter

        :return a network, zoning, or intermodal converter
        """
        if not GatewayState.gateway_is_running: raise Exception('A ConverterFactory can only be used when connection '
                                                                'to JVM present, connection not available')

        if not isinstance(converter_type, ConverterType): raise Exception("Converter type provided is not of "
                                                                          "ConverterType, unable to instantiate")

        if converter_type == ConverterType.NETWORK:
            return ConverterFactory.__create_network_converter()
        elif converter_type == ConverterType.ZONING:
            return ConverterFactory.__create_zoning_converter()
        elif converter_type == ConverterType.DEMANDS:
            return ConverterFactory.__create_demands_converter()
        elif converter_type == ConverterType.DISCRETE_DEMANDS:
            return ConverterFactory.__create_discrete_demands_converter()
        elif converter_type == ConverterType.INTERMODAL:
            return ConverterFactory.__create_intermodal_converter()
        else:
            raise Exception(f"Invalid converter type {converter_type} provided, no converter could be created")
