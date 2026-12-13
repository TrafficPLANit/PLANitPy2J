import os
import shutil
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), '../..', 'src'))

from planit import *
from test_utils import PlanitTestCase

ABSOLUTE_PATH = os.path.dirname(__file__)
ABSOLUTE_PATH_TEST_DATA = os.path.join(ABSOLUTE_PATH, '..', '..', 'testdata')
ABSOLUTE_PATH_TEST_DATA_CONVERTER = os.path.join(ABSOLUTE_PATH_TEST_DATA, 'converter')

OSM_PATH = os.path.join(ABSOLUTE_PATH_TEST_DATA_CONVERTER, 'osm')
OSM_INPUT_PATH = os.path.join(OSM_PATH, 'input')
SYDNEY_OSM_SETTINGS_FILE_PATH = os.path.join(OSM_INPUT_PATH, "osm_settings_sydney_cbd.yaml")
BERLIN_FOOTWAYS_CLOUD_OSM_SETTINGS_FILE_PATH = os.path.join(OSM_INPUT_PATH, "osm_settings_berlin_footways_cloud.yaml")
SYDNEY_PLANIT_WRITER_SETTINGS_FILE_PATH = os.path.join(OSM_INPUT_PATH, "planit_writer_sydney_cbd.yaml")
SYDNEY_MATSIM_WRITER_SETTINGS_FILE_PATH = os.path.join(OSM_INPUT_PATH, "matsim_writer_sydney_cbd.yaml")
SYDNEY_MATSIM_INTERMODAL_WRITER_SETTINGS_FILE_PATH = os.path.join(
    OSM_INPUT_PATH, "matsim_intermodal_writer_sydney_cbd.yaml")
BERLIN_FOOTWAYS_CLOUD_MATSIM_WRITER_SETTINGS_FILE_PATH = os.path.join(
    OSM_INPUT_PATH, "matsim_writer_berlin_footways_cloud.yaml")

GTFS_PATH = os.path.join(ABSOLUTE_PATH_TEST_DATA_CONVERTER, 'gtfs')
GTFS_INPUT_PATH = os.path.join(GTFS_PATH, 'input')
SYDNEY_GTFS_SETTINGS_FILE_PATH = os.path.join(GTFS_INPUT_PATH, "gtfs_reader_sydney.yaml")
SYDNEY_GTFS_PLANIT_WRITER_SETTINGS_FILE_PATH = os.path.join(GTFS_INPUT_PATH, "planit_writer_sydney.yaml")


def minimise_gtfs_sydney_warnings(gtfs_reader: GtfsIntermodalReaderWrapper) -> None:
    """ access Java utility to minimise warnings for these specific test cases"""
    gtfs_test_package = GatewayUtils.get_package_jvm().org.goplanit.gtfs.util.test
    java_settings = gtfs_reader.java.getSettings()
    gtfs_test_package.SydneyGtfsZoningSettingsUtils.minimiseVerifiedWarnings(java_settings.getZoningSettings(), True)
    gtfs_test_package.SydneyGtfsServicesSettingsUtils.minimiseVerifiedWarnings(java_settings.getServiceSettings())


def minimise_osm_sydney_warnings(osm_reader: OsmIntermodalReaderWrapper) -> None:
    """ access Java utility to minimise warnings for these specific test cases"""
    osm_test_package = GatewayUtils.get_package_jvm().org.goplanit.osm.test
    java_settings = osm_reader.java.getSettings()
    osm_test_package.OsmNetworkSettingsTestCaseUtils.sydney2023MinimiseVerifiedWarnings(
        java_settings.getNetworkSettings())
    osm_test_package.OsmPtSettingsTestCaseUtils.sydney2023MinimiseVerifiedWarnings(
        java_settings.getPublicTransportSettings())

class TestSuiteConverterOsmGtfs(PlanitTestCase):
    """ We are testing here if planit_conversions are runnable. We do not actually test the validity of the results
        as this is being done on the Java side. Here, we just make sure the readers and writers are made from settings
        files and the run does not yield any errors/exceptions
    """

    def test_network_converter_osm2matsim_cloud(self):
        # no correspondence to Java test as we explicitly test non-failure of Python code to instantiate converters
        # network converter
        network_converter = self.converter(ConverterType.NETWORK)

        # OSM reader, its input on the OSM API
        osm_reader = network_converter.create_reader(
            NetworkReaderType.OSM, [BERLIN_FOOTWAYS_CLOUD_OSM_SETTINGS_FILE_PATH])

        # MATSim writer
        matsim_writer = network_converter.create_writer(
            NetworkWriterType.MATSIM, BERLIN_FOOTWAYS_CLOUD_MATSIM_WRITER_SETTINGS_FILE_PATH)

        # perform conversion
        network_converter.convert(osm_reader, matsim_writer)


    def test_network_converter_osm2matsim_file(self):
        # no correspondence to Java test as we explicitly test non-failure of Python code to instantiate converters
        # network converter
        network_converter = self.converter(ConverterType.NETWORK)

        # OSM reader
        osm_reader = network_converter.create_reader(NetworkReaderType.OSM, [SYDNEY_OSM_SETTINGS_FILE_PATH])

        # MATSim writer
        matsim_writer = network_converter.create_writer(
            NetworkWriterType.MATSIM, SYDNEY_MATSIM_WRITER_SETTINGS_FILE_PATH)

        # perform conversion
        network_converter.convert(osm_reader, matsim_writer)

    def test_network_converter_osm2planit(self):
        # no correspondence to Java test as we explicitly test non-failure of Python code to instantiate converters
        # network converter
        network_converter = self.converter(ConverterType.NETWORK)

        # OSM reader
        osm_reader = network_converter.create_reader(NetworkReaderType.OSM, [SYDNEY_OSM_SETTINGS_FILE_PATH])

        # PLANit writer
        planit_writer = network_converter.create_writer(
            NetworkWriterType.PLANIT, SYDNEY_PLANIT_WRITER_SETTINGS_FILE_PATH)

        # perform conversion
        network_converter.convert(osm_reader, planit_writer)

    def test_intermodal_converter_osm2matsim(self):
        # no correspondence to Java test as we explicitly test non-failure of Python code to instantiate converters
        # intermodal converter
        intermodal_converter = self.converter(ConverterType.INTERMODAL)

        # OSM reader
        osm_reader = intermodal_converter.create_reader(IntermodalReaderType.OSM, [SYDNEY_OSM_SETTINGS_FILE_PATH])

        minimise_osm_sydney_warnings(osm_reader)

        # MATSim writer, its zoning also writing the files of the matrix based public transport router
        matsim_writer = intermodal_converter.create_writer(
            IntermodalWriterType.MATSIM, SYDNEY_MATSIM_INTERMODAL_WRITER_SETTINGS_FILE_PATH)

        # perform conversion
        intermodal_converter.convert(osm_reader, matsim_writer)

    def test_intermodal_converter_osm2planit(self):
        # no correspondence to Java test as we explicitly test non-failure of Python code to instantiate converters
        # intermodal converter
        intermodal_converter = self.converter(ConverterType.INTERMODAL)

        # OSM reader
        osm_reader = intermodal_converter.create_reader(IntermodalReaderType.OSM, [SYDNEY_OSM_SETTINGS_FILE_PATH])

        minimise_osm_sydney_warnings(osm_reader)

        # PLANit writer
        planit_writer = intermodal_converter.create_writer(
            IntermodalWriterType.PLANIT, SYDNEY_PLANIT_WRITER_SETTINGS_FILE_PATH)

        # perform conversion
        intermodal_converter.convert(osm_reader, planit_writer)


    def test_intermodal_converter_with_services_osmgtfs2planit(self) -> None:
        OUTPUT_PATH = os.path.join(GTFS_PATH, 'output', 'planit')
        # the GTFS diagnostics folder gtfs_reader_sydney.yaml gives, next to the PLANit files; emptied first, so only
        # this run's diagnostics are found there
        DIAGNOSTICS_PATH = os.path.join(OUTPUT_PATH, 'gtfs_diagnostics')
        shutil.rmtree(DIAGNOSTICS_PATH, ignore_errors=True)

        # no correspondence to Java test as we explicitly test non-failure of Python code to instantiate converters
        # intermodal converter
        intermodal_converter = self.converter(ConverterType.INTERMODAL)

        # OSM reader
        osm_reader = intermodal_converter.create_reader(IntermodalReaderType.OSM, [SYDNEY_OSM_SETTINGS_FILE_PATH])

        minimise_osm_sydney_warnings(osm_reader)

        # GTFS reader, the services of Thursday from 6:00 to 9:59:59 on the OSM reader's network and zoning
        gtfs_reader = intermodal_converter.create_reader(
            IntermodalReaderType.GTFS, SYDNEY_GTFS_SETTINGS_FILE_PATH, osm_reader)

        minimise_gtfs_sydney_warnings(gtfs_reader)

        # PLANit writer, writing into OUTPUT_PATH
        planit_writer = intermodal_converter.create_writer(
            IntermodalWriterType.PLANIT, SYDNEY_GTFS_PLANIT_WRITER_SETTINGS_FILE_PATH)

        # perform conversion
        intermodal_converter.convert_with_services(gtfs_reader, planit_writer)

        self.assertTrue(os.path.isfile(os.path.join(DIAGNOSTICS_PATH, 'gtfs_issue_summary.csv')))


if __name__ == '__main__':
    unittest.main()
