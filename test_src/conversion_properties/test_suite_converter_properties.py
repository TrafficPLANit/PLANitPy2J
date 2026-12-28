import os
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Callable, Dict, NamedTuple, Optional, Tuple

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), '../..', 'src'))

from py4j.protocol import Py4JJavaError

import planit as planit_package
from planit import *
from test_utils import PlanitTestCase

ABSOLUTE_PATH = os.path.dirname(__file__)
ABSOLUTE_PATH_TEST_DATA = os.path.join(ABSOLUTE_PATH, '..', '..', 'testdata')
ABSOLUTE_PATH_TEST_DATA_CONVERTER = os.path.join(ABSOLUTE_PATH_TEST_DATA, 'converter')

AUSTRALIA = "Australia"

OSM_PATH = os.path.join(ABSOLUTE_PATH_TEST_DATA_CONVERTER, 'osm')
OSM_INPUT_PATH = os.path.join(OSM_PATH, 'input')
SYDNEY_OSM_SETTINGS_FILE_PATH = os.path.join(OSM_INPUT_PATH, "osm_settings_sydney_cbd.yaml")
SYDNEY_OSM_INTERMODAL_SETTINGS_FILE_PATH = os.path.join(OSM_INPUT_PATH, "osm_settings_sydney_cbd_intermodal.yaml")

SETTINGS_PATH = os.path.join(ABSOLUTE_PATH, 'settings')
OSM_SETTINGS_BASE_FILE_PATH = os.path.join(SETTINGS_PATH, "osm_settings_base.yaml")
OSM_SETTINGS_CORRECTIONS_FILE_PATH = os.path.join(SETTINGS_PATH, "osm_settings_corrections.yaml")
OSM_SETTINGS_BASE_AND_CORRECTIONS_FILE_PATH = os.path.join(SETTINGS_PATH, "osm_settings_base_and_corrections.yaml")
PLANIT_READER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "planit_reader_input.yaml")
PLANIT_INTERMODAL_READER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "planit_intermodal_reader.yaml")
PLANIT_WRITER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "planit_writer_output.yaml")
PLANIT_NETWORK_WRITER_FILE_NAME_FILE_PATH = os.path.join(SETTINGS_PATH, "planit_network_writer_file_name.yaml")
PLANIT_INTERMODAL_WRITER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "planit_intermodal_writer.yaml")
MATSIM_WRITER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "matsim_writer_output.yaml")
MATSIM_INTERMODAL_WRITER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "matsim_intermodal_writer.yaml")
GEOIO_WRITER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "geoio_writer_output.yaml")
GEOIO_INTERMODAL_WRITER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "geoio_intermodal_writer.yaml")
TNTP_NETWORK_READER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "tntp_network_reader.yaml")
TNTP_ZONING_READER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "tntp_zoning_reader.yaml")
TNTP_DEMANDS_READER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "tntp_demands_reader.yaml")
OMNITRANS_NETWORK_READER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "omnitrans_network_reader.yaml")
OMNITRANS_ZONING_READER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "omnitrans_zoning_reader.yaml")
OMNITRANS_DEMANDS_READER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "omnitrans_demands_reader.yaml")
OMNITRANS_INTERMODAL_READER_SETTINGS_FILE_PATH = os.path.join(SETTINGS_PATH, "omnitrans_intermodal_reader.yaml")

GTFS_PATH = os.path.join(ABSOLUTE_PATH_TEST_DATA_CONVERTER, 'gtfs')
GTFS_INPUT_PATH = os.path.join(GTFS_PATH, 'input')
SYDNEY_GTFS_SETTINGS_FILE_PATH = os.path.join(GTFS_INPUT_PATH, "gtfs_reader_sydney.yaml")

ACTIVITYSIM_PATH = os.path.join(ABSOLUTE_PATH_TEST_DATA_CONVERTER, 'activitysim')
ACTIVITYSIM_INPUT_PATH = os.path.join(ACTIVITYSIM_PATH, 'input')
SYDNEY_SAMPLE_ACTIVITYSIM_SETTINGS_FILE_PATH = os.path.join(
    ACTIVITYSIM_INPUT_PATH, "activitysim_reader_sydney_sample.yaml")
TRAVEL_ZONES_PLANIT_READER_SETTINGS_FILE_PATH = os.path.join(ACTIVITYSIM_INPUT_PATH, "planit_reader_travel_zones.yaml")


def assert_time_period_hour_long_by_default(demands_settings_text: str) -> None:
    """ assert a demands reader's defaults file gives its time period, in the timePeriod section of its demands
    section, a duration of one hour
    :param demands_settings_text: the text of the defaults file
    """
    lines = demands_settings_text.splitlines()
    assert "    duration: {value: 1.0, unit: HOUR}" in lines[lines.index("  timePeriod:"):]


def create_travel_zones_zoning_reader(planit: Planit) -> ZoningReaderWrapper:
    """ the PLANit zoning reader of the Sydney travel zones of the ActivitySim test data, on its network reader, both
    made from the PLANit reader file next to them
    :param planit: whose converters make the readers
    :return the zoning reader
    """
    network_reader = planit.converter_factory.create(ConverterType.NETWORK).create_reader(
        NetworkReaderType.PLANIT, TRAVEL_ZONES_PLANIT_READER_SETTINGS_FILE_PATH)
    return planit.converter_factory.create(ConverterType.ZONING).create_reader(
        ZoningReaderType.PLANIT, TRAVEL_ZONES_PLANIT_READER_SETTINGS_FILE_PATH, network_reader)


def write_settings_differing_from_defaults(reader_or_writer, settings_file_path: str) -> None:
    """ write the settings of a reader or writer, the keys differing from their defaults, without descriptions.
    Through its Java settings, as Python does not read settings back"""
    settings_file_content = GatewayUtils.get_package_jvm().org.goplanit.utils.settings.SettingsFileContentType
    reader_or_writer.java.getSettings().writeToYamlFile(
        GatewayUtils.to_java_path(settings_file_path), settings_file_content.KEYS_DIFFERING_FROM_DEFAULTS, False)


def written_settings_differing_from_defaults(reader_or_writer, output_dir: str) -> Dict[str, str]:
    """ the settings files written for a reader or writer, the keys differing from their defaults, by file name: its
    own file, and for an intermodal reader or writer those of its nested settings next to it
    :param reader_or_writer: whose settings to write
    :param output_dir: a folder not there yet, to write the files in
    :return the text of each file written, by file name
    """
    os.makedirs(output_dir)
    write_settings_differing_from_defaults(reader_or_writer, os.path.join(output_dir, "settings.yaml"))
    return {file_name: Path(output_dir, file_name).read_text() for file_name in sorted(os.listdir(output_dir))}


def assert_written_holds(written: Dict[str, str], *texts: str) -> None:
    """ assert each text is in one of the settings files written
    :param written: the text of each file written, by file name
    :param texts: each expected in some file
    """
    for text in texts:
        assert any(text in file_text for file_text in written.values()), text


class PathOrListCase(NamedTuple):
    """ a reader or writer made from one settings file, given as a path and as a list holding only that file """
    name: str
    make: Callable[[object], object]
    settings_file: str
    texts: Tuple[str, ...]


class DefaultsCase(NamedTuple):
    """ a reader or writer made from the defaults file its converter writes, for the country given, if any """
    name: str
    converter_type: ConverterType
    reader_or_writer_type: object
    country: Optional[str]
    make: Callable[[str], object]
    texts: Tuple[str, ...] = ()
    file_names: Tuple[str, ...] = ()
    check: Optional[Callable[[str], None]] = None


class ReferenceReaders(NamedTuple):
    """ the readers the zoning, demands and GTFS readers are made on, made from the test's settings files """
    tntp_network: NetworkReaderWrapper
    tntp_zoning: ZoningReaderWrapper
    omnitrans_network: NetworkReaderWrapper
    omnitrans_zoning: ZoningReaderWrapper
    osm_intermodal: object


class TestSuiteConverterProperties(PlanitTestCase):
    """ We are testing here if planit_conversions are runnable. We do not actually test the validity of the results
        as this is being done on the Java side. Here, we just make sure the readers and writers made from settings
        files hold the settings of those files and the run does not yield any errors/exceptions
    """

    def reader_maker(self, converter_type: ConverterType, reader_type, *reference_readers) -> Callable:
        """ make readers of the given type from settings files, on the given reference reader when the type takes one
        :param converter_type: of the converter making the readers
        :param reader_type: of the readers
        :param reference_readers: the reference reader, if the type takes one
        :return a function making a reader from a settings file or a list of them
        """
        converter = self.converter(converter_type)
        return lambda settings_files: converter.create_reader(reader_type, settings_files, *reference_readers)

    def writer_maker(self, converter_type: ConverterType, writer_type) -> Callable:
        """ make writers of the given type from settings files
        :param converter_type: of the converter making the writers
        :param writer_type: of the writers
        :return a function making a writer from a settings file or a list of them
        """
        converter = self.converter(converter_type)
        return lambda settings_files: converter.create_writer(writer_type, settings_files)

    def create_reference_readers(self) -> ReferenceReaders:
        """ the readers the zoning, demands and GTFS readers are made on
        :return the readers
        """
        tntp_network = self.reader_maker(ConverterType.NETWORK, NetworkReaderType.TNTP)(
            TNTP_NETWORK_READER_SETTINGS_FILE_PATH)
        omnitrans_network = self.reader_maker(ConverterType.NETWORK, NetworkReaderType.OMNITRANS)(
            OMNITRANS_NETWORK_READER_SETTINGS_FILE_PATH)
        return ReferenceReaders(
            tntp_network,
            self.reader_maker(ConverterType.ZONING, ZoningReaderType.TNTP, tntp_network)(
                TNTP_ZONING_READER_SETTINGS_FILE_PATH),
            omnitrans_network,
            self.reader_maker(ConverterType.ZONING, ZoningReaderType.OMNITRANS, omnitrans_network)(
                OMNITRANS_ZONING_READER_SETTINGS_FILE_PATH),
            self.reader_maker(ConverterType.INTERMODAL, IntermodalReaderType.OSM)(
                SYDNEY_OSM_INTERMODAL_SETTINGS_FILE_PATH))

    def test_settings_file_as_path_or_list_gives_the_same_settings(self) -> None:
        # a reader or writer made from one settings file given as a path holds the same settings as one made from a list
        # holding only that file: those of its file and, for an intermodal one, of the files its file names. The zoning,
        # demands and GTFS readers are made on their reference readers
        references = self.create_reference_readers()
        written_for_country = ("country: Australia", "outputDirectory")
        cases = [
            PathOrListCase("PLANit network reader", self.reader_maker(ConverterType.NETWORK, NetworkReaderType.PLANIT),
                           PLANIT_READER_SETTINGS_FILE_PATH, ("inputSource",)),
            PathOrListCase("PLANit intermodal reader",
                           self.reader_maker(ConverterType.INTERMODAL, IntermodalReaderType.PLANIT),
                           PLANIT_INTERMODAL_READER_SETTINGS_FILE_PATH, ("inputSource",)),
            PathOrListCase("PLANit network writer", self.writer_maker(ConverterType.NETWORK, NetworkWriterType.PLANIT),
                           PLANIT_WRITER_SETTINGS_FILE_PATH, written_for_country),
            PathOrListCase("PLANit zoning writer", self.writer_maker(ConverterType.ZONING, ZoningWriterType.PLANIT),
                           PLANIT_WRITER_SETTINGS_FILE_PATH, written_for_country),
            PathOrListCase("PLANit demands writer", self.writer_maker(ConverterType.DEMANDS, DemandsWriterType.PLANIT),
                           PLANIT_WRITER_SETTINGS_FILE_PATH, written_for_country),
            PathOrListCase("PLANit discrete demands writer",
                           self.writer_maker(ConverterType.DISCRETE_DEMANDS, DiscreteDemandsWriterType.PLANIT),
                           PLANIT_WRITER_SETTINGS_FILE_PATH, written_for_country),
            PathOrListCase("PLANit intermodal writer",
                           self.writer_maker(ConverterType.INTERMODAL, IntermodalWriterType.PLANIT),
                           PLANIT_INTERMODAL_WRITER_SETTINGS_FILE_PATH, written_for_country),
            PathOrListCase("MATSim network writer", self.writer_maker(ConverterType.NETWORK, NetworkWriterType.MATSIM),
                           MATSIM_WRITER_SETTINGS_FILE_PATH, written_for_country + ("writeAsGZip: false",)),
            PathOrListCase("MATSim intermodal writer",
                           self.writer_maker(ConverterType.INTERMODAL, IntermodalWriterType.MATSIM),
                           MATSIM_INTERMODAL_WRITER_SETTINGS_FILE_PATH, written_for_country + ("writeAsGZip: false",)),
            PathOrListCase("GeoIO network writer", self.writer_maker(ConverterType.NETWORK, NetworkWriterType.GEOIO),
                           GEOIO_WRITER_SETTINGS_FILE_PATH, written_for_country),
            PathOrListCase("GeoIO zoning writer", self.writer_maker(ConverterType.ZONING, ZoningWriterType.GEOIO),
                           GEOIO_WRITER_SETTINGS_FILE_PATH, written_for_country),
            PathOrListCase("GeoIO intermodal writer",
                           self.writer_maker(ConverterType.INTERMODAL, IntermodalWriterType.GEOIO),
                           GEOIO_INTERMODAL_WRITER_SETTINGS_FILE_PATH, written_for_country),
            PathOrListCase("TNTP network reader", self.reader_maker(ConverterType.NETWORK, NetworkReaderType.TNTP),
                           TNTP_NETWORK_READER_SETTINGS_FILE_PATH, ("inputSource",)),
            PathOrListCase("TNTP zoning reader",
                           self.reader_maker(ConverterType.ZONING, ZoningReaderType.TNTP, references.tntp_network),
                           TNTP_ZONING_READER_SETTINGS_FILE_PATH, ("inputSource",)),
            PathOrListCase("TNTP demands reader",
                           self.reader_maker(ConverterType.DEMANDS, DemandsReaderType.TNTP, references.tntp_zoning),
                           TNTP_DEMANDS_READER_SETTINGS_FILE_PATH, ("inputSource",)),
            PathOrListCase("OmniTRANS network reader",
                           self.reader_maker(ConverterType.NETWORK, NetworkReaderType.OMNITRANS),
                           OMNITRANS_NETWORK_READER_SETTINGS_FILE_PATH, ("inputSource",)),
            PathOrListCase("OmniTRANS zoning reader",
                           self.reader_maker(
                               ConverterType.ZONING, ZoningReaderType.OMNITRANS, references.omnitrans_network),
                           OMNITRANS_ZONING_READER_SETTINGS_FILE_PATH, ("inputSource",)),
            PathOrListCase("OmniTRANS demands reader",
                           self.reader_maker(
                               ConverterType.DEMANDS, DemandsReaderType.OMNITRANS, references.omnitrans_zoning),
                           OMNITRANS_DEMANDS_READER_SETTINGS_FILE_PATH, ("demandFilesPerModeType",)),
            PathOrListCase("OmniTRANS intermodal reader",
                           self.reader_maker(ConverterType.INTERMODAL, IntermodalReaderType.OMNITRANS),
                           OMNITRANS_INTERMODAL_READER_SETTINGS_FILE_PATH, ("inputSource",)),
            PathOrListCase("GTFS intermodal reader",
                           self.reader_maker(
                               ConverterType.INTERMODAL, IntermodalReaderType.GTFS, references.osm_intermodal),
                           SYDNEY_GTFS_SETTINGS_FILE_PATH, ("dayOfWeek: THURSDAY",)),
        ]
        with tempfile.TemporaryDirectory() as output_dir:
            for case in cases:
                with self.subTest(case.name):
                    from_path = written_settings_differing_from_defaults(
                        case.make(case.settings_file), os.path.join(output_dir, case.name, "path"))
                    from_list = written_settings_differing_from_defaults(
                        case.make([case.settings_file]), os.path.join(output_dir, case.name, "list"))
                    self.assertEqual(from_path, from_list)
                    assert_written_holds(from_path, *case.texts)

    def test_defaults_file_makes_a_reader_or_writer(self) -> None:
        # the defaults file a converter writes for a reader or writer, to edit offline and give back as a settings file,
        # makes one: a writer's, OSM's and GTFS's written for the country given, holding it; a reader without a country
        # refuses one. The zoning, demands, discrete demands and GTFS readers are made on their reference readers, but
        # for the GeoIO zoning reader, which reads its zones on an empty network without one
        references = self.create_reference_readers()
        travel_zones_zoning_reader = create_travel_zones_zoning_reader(self.planit)
        country = ("country: Australia",)
        cases = [
            DefaultsCase("OSM network reader", ConverterType.NETWORK, NetworkReaderType.OSM, AUSTRALIA,
                         self.reader_maker(ConverterType.NETWORK, NetworkReaderType.OSM)),
            DefaultsCase("OSM intermodal reader", ConverterType.INTERMODAL, IntermodalReaderType.OSM, AUSTRALIA,
                         self.reader_maker(ConverterType.INTERMODAL, IntermodalReaderType.OSM)),
            DefaultsCase("PLANit network reader", ConverterType.NETWORK, NetworkReaderType.PLANIT, None,
                         self.reader_maker(ConverterType.NETWORK, NetworkReaderType.PLANIT)),
            DefaultsCase("PLANit network writer", ConverterType.NETWORK, NetworkWriterType.PLANIT, AUSTRALIA,
                         self.writer_maker(ConverterType.NETWORK, NetworkWriterType.PLANIT), country),
            DefaultsCase("PLANit discrete demands writer", ConverterType.DISCRETE_DEMANDS,
                         DiscreteDemandsWriterType.PLANIT, AUSTRALIA,
                         self.writer_maker(ConverterType.DISCRETE_DEMANDS, DiscreteDemandsWriterType.PLANIT), country),
            DefaultsCase("MATSim network writer", ConverterType.NETWORK, NetworkWriterType.MATSIM, AUSTRALIA,
                         self.writer_maker(ConverterType.NETWORK, NetworkWriterType.MATSIM), country),
            DefaultsCase("MATSim intermodal writer", ConverterType.INTERMODAL, IntermodalWriterType.MATSIM, AUSTRALIA,
                         self.writer_maker(ConverterType.INTERMODAL, IntermodalWriterType.MATSIM), country),
            DefaultsCase("GeoIO network writer", ConverterType.NETWORK, NetworkWriterType.GEOIO, AUSTRALIA,
                         self.writer_maker(ConverterType.NETWORK, NetworkWriterType.GEOIO),
                         country + ("format: GEOPACKAGE",)),
            DefaultsCase("GeoIO zoning writer", ConverterType.ZONING, ZoningWriterType.GEOIO, AUSTRALIA,
                         self.writer_maker(ConverterType.ZONING, ZoningWriterType.GEOIO),
                         country + ("format: GEOPACKAGE",)),
            DefaultsCase("MATSim discrete demands writer", ConverterType.DISCRETE_DEMANDS,
                         DiscreteDemandsWriterType.MATSIM, AUSTRALIA,
                         self.writer_maker(ConverterType.DISCRETE_DEMANDS, DiscreteDemandsWriterType.MATSIM), country),
            DefaultsCase("GeoIO zoning reader", ConverterType.ZONING, ZoningReaderType.GEOIO, None,
                         self.reader_maker(ConverterType.ZONING, ZoningReaderType.GEOIO),
                         ("idMapperType: EXTERNAL_ID",)),
            DefaultsCase("GeoIO intermodal writer", ConverterType.INTERMODAL, IntermodalWriterType.GEOIO, AUSTRALIA,
                         self.writer_maker(ConverterType.INTERMODAL, IntermodalWriterType.GEOIO),
                         country + ("format: GEOPACKAGE",)),
            DefaultsCase("TNTP network reader", ConverterType.NETWORK, NetworkReaderType.TNTP, None,
                         self.reader_maker(ConverterType.NETWORK, NetworkReaderType.TNTP), ("sourceCrs: EPSG:404000",)),
            DefaultsCase("TNTP zoning reader", ConverterType.ZONING, ZoningReaderType.TNTP, None,
                         self.reader_maker(ConverterType.ZONING, ZoningReaderType.TNTP, references.tntp_network)),
            DefaultsCase("TNTP demands reader", ConverterType.DEMANDS, DemandsReaderType.TNTP, None,
                         self.reader_maker(ConverterType.DEMANDS, DemandsReaderType.TNTP, references.tntp_zoning),
                         check=assert_time_period_hour_long_by_default),
            DefaultsCase("OmniTRANS network reader", ConverterType.NETWORK, NetworkReaderType.OMNITRANS, None,
                         self.reader_maker(ConverterType.NETWORK, NetworkReaderType.OMNITRANS),
                         ("sourceCrs: EPSG:28992",)),
            DefaultsCase("OmniTRANS zoning reader", ConverterType.ZONING, ZoningReaderType.OMNITRANS, None,
                         self.reader_maker(
                             ConverterType.ZONING, ZoningReaderType.OMNITRANS, references.omnitrans_network)),
            DefaultsCase("OmniTRANS demands reader", ConverterType.DEMANDS, DemandsReaderType.OMNITRANS, None,
                         self.reader_maker(
                             ConverterType.DEMANDS, DemandsReaderType.OMNITRANS, references.omnitrans_zoning),
                         check=assert_time_period_hour_long_by_default),
            DefaultsCase("OmniTRANS intermodal reader", ConverterType.INTERMODAL, IntermodalReaderType.OMNITRANS, None,
                         self.reader_maker(ConverterType.INTERMODAL, IntermodalReaderType.OMNITRANS)),
            DefaultsCase("ActivitySim reader", ConverterType.DISCRETE_DEMANDS, DiscreteDemandsReaderType.ACTIVITYSIM,
                         None, self.reader_maker(ConverterType.DISCRETE_DEMANDS, DiscreteDemandsReaderType.ACTIVITYSIM,
                                                 travel_zones_zoning_reader),
                         file_names=("defaults_zoning.yaml",)),
            DefaultsCase("PLANit discrete demands reader", ConverterType.DISCRETE_DEMANDS,
                         DiscreteDemandsReaderType.PLANIT, None,
                         self.reader_maker(ConverterType.DISCRETE_DEMANDS, DiscreteDemandsReaderType.PLANIT,
                                           travel_zones_zoning_reader)),
            DefaultsCase("GTFS reader", ConverterType.INTERMODAL, IntermodalReaderType.GTFS, AUSTRALIA,
                         self.reader_maker(
                             ConverterType.INTERMODAL, IntermodalReaderType.GTFS, references.osm_intermodal),
                         country),
        ]
        with tempfile.TemporaryDirectory() as settings_dir:
            for case in cases:
                with self.subTest(case.name):
                    converter = self.converter(case.converter_type)
                    case_dir = os.path.join(settings_dir, case.name)
                    os.makedirs(case_dir)
                    defaults_file = os.path.join(case_dir, "defaults.yaml")
                    converter.write_default_settings_file(case.reader_or_writer_type, defaults_file, case.country)
                    written = {path.name: path.read_text() for path in Path(case_dir).iterdir()}
                    assert_written_holds(written, *case.texts)
                    for file_name in case.file_names:
                        self.assertIn(file_name, written)
                    if case.check:
                        case.check(written["defaults.yaml"])
                    self.assertIsNotNone(case.make(defaults_file).java.getSettings())
                    if case.country is None:
                        with self.assertRaises(ValueError):
                            converter.write_default_settings_file(
                                case.reader_or_writer_type, os.path.join(case_dir, "refused.yaml"), AUSTRALIA)

    def test_osm_reader_later_settings_file_wins(self) -> None:
        # made from a base file and its corrections, an OSM reader holds the same settings as one made from a single
        # file holding both, and not those of the base file alone
        make = self.reader_maker(ConverterType.INTERMODAL, IntermodalReaderType.OSM)
        with tempfile.TemporaryDirectory() as output_dir:
            written_settings = {
                name: written_settings_differing_from_defaults(make(files), os.path.join(output_dir, name))
                for name, files in [("base", [OSM_SETTINGS_BASE_FILE_PATH]),
                                    ("stacked", [OSM_SETTINGS_BASE_FILE_PATH, OSM_SETTINGS_CORRECTIONS_FILE_PATH]),
                                    ("single", [OSM_SETTINGS_BASE_AND_CORRECTIONS_FILE_PATH])]}
            assert written_settings["stacked"] == written_settings["single"]
            assert written_settings["stacked"] != written_settings["base"]

    def test_osm_reader_refuses_unknown_key(self) -> None:
        with tempfile.TemporaryDirectory() as settings_dir:
            settings_file_path = os.path.join(settings_dir, "osm_settings_unknown_key.yaml")
            Path(settings_file_path).write_text(
                "planitOsmConverterSettings: 1\nintermodal:\n  network:\n    noSuchKey: true\n")
            with self.assertRaises(Py4JJavaError):
                self.converter(ConverterType.INTERMODAL).create_reader(IntermodalReaderType.OSM, [settings_file_path])

    def test_osm_reader_from_settings_files_only(self) -> None:
        # an OSM reader is made from one settings file or a list of them only, its country the key country of the
        # files
        network_converter = self.converter(ConverterType.NETWORK)
        with self.assertRaises(ValueError):
            network_converter.create_reader(NetworkReaderType.OSM, [])
        assert network_converter.create_reader(NetworkReaderType.OSM, SYDNEY_OSM_SETTINGS_FILE_PATH) is not None

    def test_reader_without_settings_files_refused(self) -> None:
        # every reader is made from settings files only, so each converter asked for any of its readers without
        # settings files, or with an empty list of them, refuses
        for converter_type, reader_types in ((ConverterType.NETWORK, NetworkReaderType),
                                             (ConverterType.ZONING, ZoningReaderType),
                                             (ConverterType.DEMANDS, DemandsReaderType),
                                             (ConverterType.DISCRETE_DEMANDS, DiscreteDemandsReaderType),
                                             (ConverterType.INTERMODAL, IntermodalReaderType)):
            converter = self.converter(converter_type)
            for reader_type in reader_types:
                with self.assertRaises(TypeError, msg=str(reader_type)):
                    converter.create_reader(reader_type)
                with self.assertRaises(ValueError, msg=str(reader_type)):
                    converter.create_reader(reader_type, [])

    def test_planit_zoning_and_demands_readers_from_settings_files(self) -> None:
        # made from a settings file, the zoning and demands readers take the reference reader they take otherwise
        network_reader = self.reader_maker(ConverterType.NETWORK, NetworkReaderType.PLANIT)(
            PLANIT_READER_SETTINGS_FILE_PATH)
        zoning_reader = self.reader_maker(ConverterType.ZONING, ZoningReaderType.PLANIT, network_reader)(
            PLANIT_READER_SETTINGS_FILE_PATH)
        demands_reader = self.reader_maker(ConverterType.DEMANDS, DemandsReaderType.PLANIT, zoning_reader)(
            PLANIT_READER_SETTINGS_FILE_PATH)
        network_input_source = network_reader.java.getSettings().getInputSource()
        assert network_input_source.equals(zoning_reader.java.getSettings().getInputSource())
        assert network_input_source.equals(demands_reader.java.getSettings().getInputSource())

    def test_planit_writer_later_settings_file_wins(self) -> None:
        # made from the files of the output folder and of a file name, the writer holds both, the later file adding
        # its file name
        writer = self.writer_maker(ConverterType.NETWORK, NetworkWriterType.PLANIT)(
            [PLANIT_WRITER_SETTINGS_FILE_PATH, PLANIT_NETWORK_WRITER_FILE_NAME_FILE_PATH])
        assert writer.java.getSettings().getFileName() == "network_from_settings.xml"
        assert writer.java.getSettings().getCountry() == AUSTRALIA

    def test_planit_writer_settings_file_refused_by_geoio(self) -> None:
        # a PLANit writer file given to the GeoIO writer is refused, of another header
        with self.assertRaises(Py4JJavaError):
            self.writer_maker(ConverterType.NETWORK, NetworkWriterType.GEOIO)(PLANIT_WRITER_SETTINGS_FILE_PATH)

    def test_geoio_writer_type_shape_names_geoio(self) -> None:
        # the writer type SHAPE names the same writers as GEOIO
        assert NetworkWriterType.SHAPE is NetworkWriterType.GEOIO
        assert ZoningWriterType.SHAPE is ZoningWriterType.GEOIO
        assert IntermodalWriterType.SHAPE is IntermodalWriterType.GEOIO

    def test_geoio_network_writer_format_from_settings_file(self) -> None:
        # the GeoIO network writer writes shape files when its settings file holds format: SHAPE, as a Java writer made
        # from that file does
        network_converter = self.converter(ConverterType.NETWORK)
        with tempfile.TemporaryDirectory() as work_dir:
            settings_file_path = os.path.join(work_dir, "geoio_shape_writer.yaml")
            Path(settings_file_path).write_text(
                "planitGeoIoWriterSettings: 1\noutputDirectory: from_file\nformat: SHAPE\n")
            network_converter.convert(
                network_converter.create_reader(NetworkReaderType.PLANIT, PLANIT_READER_SETTINGS_FILE_PATH),
                network_converter.create_writer(NetworkWriterType.GEOIO, settings_file_path))
            assert any(name.endswith(".shp") for name in os.listdir(os.path.join(work_dir, "from_file")))

    def test_gtfs_reader_needs_a_reference_reader(self) -> None:
        # a GTFS intermodal reader is made on the network and zoning of a reference reader, refused without one
        with self.assertRaises(ValueError):
            self.converter(ConverterType.INTERMODAL).create_reader(
                IntermodalReaderType.GTFS, SYDNEY_GTFS_SETTINGS_FILE_PATH)

    def test_activitysim_reader_from_settings_files_given_a_zoning_reader_or_not(self) -> None:
        # ActivitySim's reader made from settings files holds the same settings given a zoning reader as when it reads
        # the zoning its files name
        discrete_demands_converter = self.converter(ConverterType.DISCRETE_DEMANDS)
        with tempfile.TemporaryDirectory() as output_dir:
            given_zoning_reader = written_settings_differing_from_defaults(
                discrete_demands_converter.create_reader(
                    DiscreteDemandsReaderType.ACTIVITYSIM, SYDNEY_SAMPLE_ACTIVITYSIM_SETTINGS_FILE_PATH,
                    create_travel_zones_zoning_reader(self.planit)),
                os.path.join(output_dir, "given_zoning_reader"))
            zoning_from_files = written_settings_differing_from_defaults(
                discrete_demands_converter.create_reader(
                    DiscreteDemandsReaderType.ACTIVITYSIM, [SYDNEY_SAMPLE_ACTIVITYSIM_SETTINGS_FILE_PATH]),
                os.path.join(output_dir, "zoning_from_files"))
            assert given_zoning_reader == zoning_from_files
            assert "planitZoneColumn: TZ_ID" in given_zoning_reader["settings.yaml"]

    def test_intermodal_converter_omnitrans2planit_from_settings_files(self) -> None:
        # the 10 by 10 grid export converted to PLANit by the OmniTRANS intermodal reader made from settings files,
        # writing the network and zoning files the PLANit writer's settings name
        intermodal_converter = self.converter(ConverterType.INTERMODAL)
        with tempfile.TemporaryDirectory() as output_dir:
            Path(output_dir, "planit_writer.yaml").write_text("planitIoWriterSettings: 1\noutputDirectory: grid\n")
            writer_file = os.path.join(output_dir, "planit_intermodal_writer.yaml")
            Path(writer_file).write_text(
                "planitIoWriterSettings: 1\nintermodal:\n  network: planit_writer.yaml\n  zoning: planit_writer.yaml\n")
            reader = intermodal_converter.create_reader(
                IntermodalReaderType.OMNITRANS, OMNITRANS_INTERMODAL_READER_SETTINGS_FILE_PATH)
            writer = intermodal_converter.create_writer(IntermodalWriterType.PLANIT, writer_file)

            intermodal_converter.convert(reader, writer)

            assert sorted(os.listdir(os.path.join(output_dir, "grid"))) == ["network.xml", "zoning.xml"]

    def test_network_readers_are_network_reader_wrappers(self) -> None:
        # the OSM, PLANit, TNTP and OmniTRANS network readers are network reader wrappers, not zoning reader wrappers
        for reader_type, settings_file in ((NetworkReaderType.OSM, SYDNEY_OSM_SETTINGS_FILE_PATH),
                                           (NetworkReaderType.PLANIT, PLANIT_READER_SETTINGS_FILE_PATH),
                                           (NetworkReaderType.TNTP, TNTP_NETWORK_READER_SETTINGS_FILE_PATH),
                                           (NetworkReaderType.OMNITRANS, OMNITRANS_NETWORK_READER_SETTINGS_FILE_PATH)):
            reader = self.reader_maker(ConverterType.NETWORK, reader_type)(settings_file)
            assert isinstance(reader, NetworkReaderWrapper), type(reader).__name__
            assert not isinstance(reader, ZoningReaderWrapper), type(reader).__name__

    def test_readers_and_writers_offer_no_settings(self) -> None:
        # a reader or writer holds the settings its files give and offers none to change in code, and Python has no
        # enums of its own for the values of settings
        reader = self.reader_maker(ConverterType.NETWORK, NetworkReaderType.PLANIT)(PLANIT_READER_SETTINGS_FILE_PATH)
        writer = self.writer_maker(ConverterType.NETWORK, NetworkWriterType.PLANIT)(PLANIT_WRITER_SETTINGS_FILE_PATH)
        with self.assertRaises(AttributeError):
            reader.settings.set_input_directory("elsewhere")
        with self.assertRaises(AttributeError):
            writer.settings.set_country("Germany")
        for name in ("TimeUnits", "SpeedUnits", "LengthUnits", "TntpFileColumnType", "GeoIoFormat"):
            assert not hasattr(planit_package, name), name


if __name__ == '__main__':
    unittest.main()
