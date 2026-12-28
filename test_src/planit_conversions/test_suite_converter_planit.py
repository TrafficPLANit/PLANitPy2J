import os
import sys
import time
import unittest
from typing import List

sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), '../..', 'src'))

from py4j.java_gateway import JavaObject

from planit import *
from test_utils import PlanitTestCase

ABSOLUTE_PATH = os.path.dirname(__file__)

SETTINGS_PATH = os.path.join(ABSOLUTE_PATH, '..', 'conversion_properties', 'settings')
PLANIT_READER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "planit_reader_input.yaml")
PLANIT_INTERMODAL_READER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "planit_intermodal_reader.yaml")
PLANIT_WRITER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "planit_writer_output.yaml")
PLANIT_INTERMODAL_WRITER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "planit_intermodal_writer.yaml")
MATSIM_INTERMODAL_WRITER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "matsim_intermodal_writer.yaml")
GEOIO_INTERMODAL_WRITER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "geoio_intermodal_writer.yaml")
PLANIT_DISCRETE_DEMANDS_READER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "planit_reader_discrete_demands.yaml")
MATSIM_DISCRETE_DEMANDS_WRITER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "matsim_discrete_demands_writer.yaml")
GEOIO_ZONING_READER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "geoio_zoning_reader.yaml")
PLANIT_WRITER_GEOIO_ZONES_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "planit_writer_geoio_zones.yaml")


def written_since(java_writer_settings: List[JavaObject], start_time: float) -> bool:
    """ whether the file each PLANit writer's settings name, in their output directory, was written since the given time
    :param java_writer_settings: of PLANit writers of one file each, giving the output directory and the file name
    :param start_time: in seconds since the epoch
    :return true when each was written since
    """
    return all(os.path.getmtime(os.path.join(settings.getOutputDirectory(), settings.getFileName())) >= start_time
               for settings in java_writer_settings)


def written_zone_count(java_writer_settings: JavaObject) -> int:
    """ the number of zones in the zoning file the PLANit zoning writer's settings name
    :param java_writer_settings: of the PLANit zoning writer
    :return the number of zones written
    """
    with open(os.path.join(java_writer_settings.getOutputDirectory(), java_writer_settings.getFileName())) as file:
        return file.read().count("<zone ")


class TestSuiteConverterPlanit(PlanitTestCase):
    """ We are testing here if planit_conversions are runnable. We do not actually test the validity of the results
        as this is being done on the Java side. Here, we just make sure the readers and writers are made from settings
        files and the run does not yield any errors/exceptions
    """

    def test_intermodal_converter_with_services_planit2geoio(self) -> None:
        # intermodal converter
        intermodal_converter = self.converter(ConverterType.INTERMODAL)

        # PLANit reader and GeoIO (GIS geometry) writer, each made from a settings file naming the file of each of its
        # nested settings
        planit_reader = intermodal_converter.create_reader(
            IntermodalReaderType.PLANIT, PLANIT_INTERMODAL_READER_SETTINGS_FILE_PATH)
        geo_writer = intermodal_converter.create_writer(
            IntermodalWriterType.GEOIO, GEOIO_INTERMODAL_WRITER_SETTINGS_FILE_PATH)

        # the ids written are set on the writer, not in its settings
        geo_writer.set_id_mapper_type(IdMapperType.XML)
        assert geo_writer.get_id_mapper_type() is IdMapperType.XML

        # perform conversion
        intermodal_converter.convert_with_services(planit_reader, geo_writer)

    def test_intermodal_converter_with_services_planit2matsim(self) -> None:
        start_time = time.time()
        intermodal_converter = self.converter(ConverterType.INTERMODAL)

        # PLANit reader and MATSim writer, each made from a settings file naming the file of each of its nested settings
        planit_reader = intermodal_converter.create_reader(
            IntermodalReaderType.PLANIT, PLANIT_INTERMODAL_READER_SETTINGS_FILE_PATH)
        matsim_writer = intermodal_converter.create_writer(
            IntermodalWriterType.MATSIM, MATSIM_INTERMODAL_WRITER_SETTINGS_FILE_PATH)

        # perform conversion
        intermodal_converter.convert_with_services(planit_reader, matsim_writer)

        # the network and the transit schedule are written to the files the settings name, not gzipped as they ask
        java_settings = matsim_writer.java.getSettings()
        for part_settings in [java_settings.getNetworkSettings(), java_settings.getPtServicesSettings()]:
            written_file = os.path.join(part_settings.getOutputDirectory(), part_settings.getFileName() + ".xml")
            assert os.path.getmtime(written_file) >= start_time, written_file

    def test_zoning_converter_planit2planit(self) -> None:
        start_time = time.time()
        planit_net_reader = self.converter(ConverterType.NETWORK).create_reader(
            NetworkReaderType.PLANIT, PLANIT_READER_SETTINGS_FILE_PATH)

        # zoning converter
        converter: ZoningConverter = self.converter(ConverterType.ZONING)
        planit_zon_reader = converter.create_reader(
            ZoningReaderType.PLANIT, PLANIT_READER_SETTINGS_FILE_PATH, planit_net_reader)

        # PLANit writer made before anything is read; the converter gives it the network the reader read
        planit_writer = converter.create_writer(ZoningWriterType.PLANIT, PLANIT_WRITER_SETTINGS_FILE_PATH)

        # perform conversion
        converter.convert(planit_zon_reader, planit_writer)
        assert written_since([planit_writer.java.getSettings()], start_time)

    def test_intermodal_converter_planit2planit(self) -> None:
        start_time = time.time()
        intermodal_converter = self.converter(ConverterType.INTERMODAL)

        # PLANit reader and writer, each made from a settings file naming the file of each of its nested settings
        planit_reader = intermodal_converter.create_reader(
            IntermodalReaderType.PLANIT, PLANIT_INTERMODAL_READER_SETTINGS_FILE_PATH)
        planit_writer = intermodal_converter.create_writer(
            IntermodalWriterType.PLANIT, PLANIT_INTERMODAL_WRITER_SETTINGS_FILE_PATH)

        # the same reader and writer convert twice without problems: a reader made by the factory creates new
        # entities for each read, rather than populating those of the previous read
        intermodal_converter.convert(planit_reader, planit_writer)
        intermodal_converter.convert_with_services(planit_reader, planit_writer)
        java_settings = planit_writer.java.getSettings()
        assert written_since([java_settings.getNetworkSettings(), java_settings.getZoningSettings(),
                              java_settings.getServiceNetworkSettings(), java_settings.getRoutedServicesSettings()],
                             start_time)

    def test_network_converter_planit2planit(self) -> None:
        start_time = time.time()
        # network converter
        network_converter = self.converter(ConverterType.NETWORK)

        # PLANit reader and writer, each made from a settings file
        planit_reader = network_converter.create_reader(NetworkReaderType.PLANIT, PLANIT_READER_SETTINGS_FILE_PATH)
        planit_writer = network_converter.create_writer(NetworkWriterType.PLANIT, PLANIT_WRITER_SETTINGS_FILE_PATH)

        # perform conversion
        network_converter.convert(planit_reader, planit_writer)
        assert written_since([planit_writer.java.getSettings()], start_time)

    def test_discrete_demands_converter_planit2matsim(self) -> None:
        start_time = time.time()
        # a small network of one layer, five zones and the discrete demands on them, read by the PLANit readers made
        # from one settings file naming their folder
        planit_net_reader = self.converter(ConverterType.NETWORK).create_reader(
            NetworkReaderType.PLANIT, PLANIT_DISCRETE_DEMANDS_READER_SETTINGS_FILE_PATH)
        planit_zon_reader = self.converter(ConverterType.ZONING).create_reader(
            ZoningReaderType.PLANIT, PLANIT_DISCRETE_DEMANDS_READER_SETTINGS_FILE_PATH, planit_net_reader)

        # discrete demands converter
        converter = self.converter(ConverterType.DISCRETE_DEMANDS)
        planit_reader = converter.create_reader(
            DiscreteDemandsReaderType.PLANIT, PLANIT_DISCRETE_DEMANDS_READER_SETTINGS_FILE_PATH, planit_zon_reader)

        # MATSim writer made before anything is read; the converter gives it the network and zoning the reader read
        matsim_writer = converter.create_writer(
            DiscreteDemandsWriterType.MATSIM, MATSIM_DISCRETE_DEMANDS_WRITER_SETTINGS_FILE_PATH)

        # perform conversion
        converter.convert(planit_reader, matsim_writer)

        # the plans are written to the file the settings name, not gzipped as they ask
        java_settings = matsim_writer.java.getSettings()
        written_file = os.path.join(java_settings.getOutputDirectory(), java_settings.getFileName() + ".xml")
        assert os.path.getmtime(written_file) >= start_time, written_file
        assert matsim_writer.java.getWriterStats().getPersonsWritten() == 4

    def test_zoning_converter_geoio2planit(self) -> None:
        start_time = time.time()
        # the GeoIO reader reads the three zones of a small GeoPackage, without a network reader on an empty network
        converter = self.converter(ConverterType.ZONING)
        geoio_reader = converter.create_reader(ZoningReaderType.GEOIO, GEOIO_ZONING_READER_SETTINGS_FILE_PATH)
        planit_writer = converter.create_writer(ZoningWriterType.PLANIT, PLANIT_WRITER_GEOIO_ZONES_SETTINGS_FILE_PATH)

        # perform conversion
        converter.convert(geoio_reader, planit_writer)
        assert written_since([planit_writer.java.getSettings()], start_time)
        assert geoio_reader.java.getReferenceNetwork().isEmpty()
        assert written_zone_count(planit_writer.java.getSettings()) == 3

    def test_zoning_converter_geoio2planit_on_network(self) -> None:
        start_time = time.time()
        # the GeoIO reader reads the zones onto the network the PLANit network reader reads, upon reading the zones
        planit_net_reader = self.converter(ConverterType.NETWORK).create_reader(
            NetworkReaderType.PLANIT, PLANIT_DISCRETE_DEMANDS_READER_SETTINGS_FILE_PATH)
        converter = self.converter(ConverterType.ZONING)
        geoio_reader = converter.create_reader(
            ZoningReaderType.GEOIO, GEOIO_ZONING_READER_SETTINGS_FILE_PATH, planit_net_reader)
        planit_writer = converter.create_writer(ZoningWriterType.PLANIT, PLANIT_WRITER_GEOIO_ZONES_SETTINGS_FILE_PATH)

        # perform conversion
        converter.convert(geoio_reader, planit_writer)
        assert written_since([planit_writer.java.getSettings()], start_time)
        assert geoio_reader.java.getReferenceNetwork().getTransportLayers().size() == 1
        assert written_zone_count(planit_writer.java.getSettings()) == 3


if __name__ == '__main__':
    unittest.main()
