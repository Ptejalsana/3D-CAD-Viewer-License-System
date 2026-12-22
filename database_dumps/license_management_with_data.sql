--
-- PostgreSQL database dump
--

\restrict nL5SMg8ry838DanjNE4Hw2gTP9hSIWA8OFRM4IUnvlsQGnbjRobc08e77QxLhbT

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

DROP DATABASE IF EXISTS license_management;
--
-- Name: license_management; Type: DATABASE; Schema: -; Owner: -
--

CREATE DATABASE license_management WITH TEMPLATE = template0 ENCODING = 'UTF8' LOCALE_PROVIDER = libc LOCALE = 'English_India.1252';


\unrestrict nL5SMg8ry838DanjNE4Hw2gTP9hSIWA8OFRM4IUnvlsQGnbjRobc08e77QxLhbT
\connect license_management
\restrict nL5SMg8ry838DanjNE4Hw2gTP9hSIWA8OFRM4IUnvlsQGnbjRobc08e77QxLhbT

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: LMS_schema; Type: SCHEMA; Schema: -; Owner: -
--

CREATE SCHEMA "LMS_schema";


--
-- Name: license ; Type: SCHEMA; Schema: -; Owner: -
--

CREATE SCHEMA "license ";


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: companies; Type: TABLE; Schema: LMS_schema; Owner: -
--

CREATE TABLE "LMS_schema".companies (
    id integer NOT NULL,
    company_id character varying(100) NOT NULL,
    company_name character varying(255) NOT NULL,
    supervisor_name character varying(255) NOT NULL,
    supervisor_email character varying(255) NOT NULL,
    supervisor_phone character varying(50),
    logo_path character varying(500),
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL
);


--
-- Name: companies_id_seq; Type: SEQUENCE; Schema: LMS_schema; Owner: -
--

CREATE SEQUENCE "LMS_schema".companies_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: companies_id_seq; Type: SEQUENCE OWNED BY; Schema: LMS_schema; Owner: -
--

ALTER SEQUENCE "LMS_schema".companies_id_seq OWNED BY "LMS_schema".companies.id;


--
-- Name: license_activations; Type: TABLE; Schema: LMS_schema; Owner: -
--

CREATE TABLE "LMS_schema".license_activations (
    id integer NOT NULL,
    license_id integer,
    company_id integer NOT NULL,
    device_name character varying(255) NOT NULL,
    mac_address character varying(100) NOT NULL,
    system_uuid character varying(100),
    motherboard_serial character varying(255),
    bios_serial character varying(255),
    disk_serial character varying(255),
    fingerprint character varying(255),
    status character varying(50) DEFAULT 'ACTIVE'::character varying NOT NULL,
    activation_date timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    last_seen timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    deactivated_at timestamp with time zone,
    rejection_reason text,
    license_file_path character varying(500),
    submitted_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL
);


--
-- Name: license_activations_id_seq; Type: SEQUENCE; Schema: LMS_schema; Owner: -
--

CREATE SEQUENCE "LMS_schema".license_activations_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: license_activations_id_seq; Type: SEQUENCE OWNED BY; Schema: LMS_schema; Owner: -
--

ALTER SEQUENCE "LMS_schema".license_activations_id_seq OWNED BY "LMS_schema".license_activations.id;


--
-- Name: licenses; Type: TABLE; Schema: LMS_schema; Owner: -
--

CREATE TABLE "LMS_schema".licenses (
    id integer NOT NULL,
    company_id integer NOT NULL,
    license_key text NOT NULL,
    license_id character varying(100),
    product_name character varying(100) DEFAULT '3D Model Viewer'::character varying,
    target_mac character varying(100),
    fingerprint character varying(255),
    number_of_licenses integer DEFAULT 1 NOT NULL,
    issue_date date DEFAULT CURRENT_DATE NOT NULL,
    expiry_date date DEFAULT (CURRENT_DATE + '365 days'::interval) NOT NULL,
    is_suspended boolean DEFAULT false NOT NULL,
    suspension_reason text,
    notes text,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL
);


--
-- Name: licenses_id_seq; Type: SEQUENCE; Schema: LMS_schema; Owner: -
--

CREATE SEQUENCE "LMS_schema".licenses_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: licenses_id_seq; Type: SEQUENCE OWNED BY; Schema: LMS_schema; Owner: -
--

ALTER SEQUENCE "LMS_schema".licenses_id_seq OWNED BY "LMS_schema".licenses.id;


--
-- Name: companies; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.companies (
    id integer NOT NULL,
    company_id character varying(20) NOT NULL,
    company_name character varying(200) NOT NULL,
    supervisor_name character varying(100) NOT NULL,
    supervisor_email character varying(150) NOT NULL,
    supervisor_phone character varying(20),
    logo_path character varying(500),
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: companies_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.companies_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: companies_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.companies_id_seq OWNED BY public.companies.id;


--
-- Name: license_activations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.license_activations (
    id integer NOT NULL,
    license_id integer,
    company_id integer NOT NULL,
    device_name character varying(200) NOT NULL,
    mac_address character varying(17) NOT NULL,
    status character varying(20) NOT NULL,
    activation_date timestamp with time zone,
    last_seen timestamp with time zone,
    deactivated_at timestamp with time zone,
    rejection_reason text,
    license_file_path character varying(500),
    submitted_at timestamp with time zone DEFAULT now() NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    system_uuid character varying(100),
    motherboard_serial character varying(255),
    bios_serial character varying(255),
    disk_serial character varying(255),
    fingerprint character varying(255)
);


--
-- Name: license_activations_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.license_activations_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: license_activations_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.license_activations_id_seq OWNED BY public.license_activations.id;


--
-- Name: licenses; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.licenses (
    id integer NOT NULL,
    company_id integer NOT NULL,
    license_key text NOT NULL,
    number_of_licenses integer NOT NULL,
    issue_date date NOT NULL,
    expiry_date date NOT NULL,
    is_suspended boolean NOT NULL,
    suspension_reason text,
    notes text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    license_id character varying(100),
    product_name character varying(100),
    target_mac character varying(100),
    fingerprint character varying(255)
);


--
-- Name: licenses_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.licenses_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: licenses_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.licenses_id_seq OWNED BY public.licenses.id;


--
-- Name: login_logs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.login_logs (
    id integer NOT NULL,
    company_id integer NOT NULL,
    license_id integer,
    user_id integer,
    login_time timestamp with time zone DEFAULT now() NOT NULL,
    logout_time timestamp with time zone,
    ip_address character varying(45),
    device_name character varying(200),
    session_token character varying(200)
);


--
-- Name: login_logs_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.login_logs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: login_logs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.login_logs_id_seq OWNED BY public.login_logs.id;


--
-- Name: software_versions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.software_versions (
    id integer NOT NULL,
    version character varying(20) NOT NULL,
    installer_url character varying(500),
    release_date date NOT NULL,
    release_notes text,
    is_current boolean NOT NULL,
    min_compatible_version character varying(20),
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: software_versions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.software_versions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: software_versions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.software_versions_id_seq OWNED BY public.software_versions.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.users (
    id integer NOT NULL,
    name character varying(100) NOT NULL,
    email character varying(150) NOT NULL,
    password_hash character varying(255) NOT NULL,
    role character varying(20) NOT NULL,
    is_active boolean NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: companies id; Type: DEFAULT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".companies ALTER COLUMN id SET DEFAULT nextval('"LMS_schema".companies_id_seq'::regclass);


--
-- Name: license_activations id; Type: DEFAULT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".license_activations ALTER COLUMN id SET DEFAULT nextval('"LMS_schema".license_activations_id_seq'::regclass);


--
-- Name: licenses id; Type: DEFAULT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".licenses ALTER COLUMN id SET DEFAULT nextval('"LMS_schema".licenses_id_seq'::regclass);


--
-- Name: companies id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.companies ALTER COLUMN id SET DEFAULT nextval('public.companies_id_seq'::regclass);


--
-- Name: license_activations id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.license_activations ALTER COLUMN id SET DEFAULT nextval('public.license_activations_id_seq'::regclass);


--
-- Name: licenses id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.licenses ALTER COLUMN id SET DEFAULT nextval('public.licenses_id_seq'::regclass);


--
-- Name: login_logs id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.login_logs ALTER COLUMN id SET DEFAULT nextval('public.login_logs_id_seq'::regclass);


--
-- Name: software_versions id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.software_versions ALTER COLUMN id SET DEFAULT nextval('public.software_versions_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Data for Name: companies; Type: TABLE DATA; Schema: LMS_schema; Owner: -
--



--
-- Data for Name: license_activations; Type: TABLE DATA; Schema: LMS_schema; Owner: -
--



--
-- Data for Name: licenses; Type: TABLE DATA; Schema: LMS_schema; Owner: -
--



--
-- Data for Name: companies; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.companies (id, company_id, company_name, supervisor_name, supervisor_email, supervisor_phone, logo_path, created_at, updated_at) VALUES (1, 'COMP-CMTI', 'CMTI', 'CMTI Admin', 'radhachandu2001@gmail.com', '+917259250838', NULL, '2026-10-28 16:24:14.914594+05:30', '2026-12-02 17:14:01.672275+05:30');


--
-- Data for Name: license_activations; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.license_activations (id, license_id, company_id, device_name, mac_address, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint) VALUES (1, 1, 1, 'HOST', 'DA:B3:2F:05:1C:61', 'ACTIVE', NULL, NULL, NULL, NULL, NULL, '2026-10-28 16:24:35.32388+05:30', '2026-10-28 16:24:35.32388+05:30', '2026-10-28 16:24:35.32388+05:30', 'UUID', 'MB', 'BIOS', 'DISK', 'FP_TEST');
INSERT INTO public.license_activations (id, license_id, company_id, device_name, mac_address, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint) VALUES (2, 3, 1, 'SANA', 'DA:B3:2F:05:1C:61', 'ACTIVE', '2026-10-28 16:26:47.120529+05:30', '2026-10-28 16:26:47.120529+05:30', NULL, NULL, NULL, '2026-10-28 16:26:47.120529+05:30', '2026-10-28 16:26:47.120529+05:30', '2026-10-28 16:26:47.120529+05:30', '4C4C4544-0043-3010-8043-B8C04F4E3234', '/8C0CN24/CNWSC004751ZC0/', '8C0CN24', '8CE3_8E10_0318_B6C1.', 'A3F94C7A943CB695600F260AEA686F1A118853A7564D8E33D23F153743C6CF6E');
INSERT INTO public.license_activations (id, license_id, company_id, device_name, mac_address, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint) VALUES (3, 5, 1, 'SANA', 'D8:B3:2F:05:1C:62', 'ACTIVE', '2026-10-28 16:33:04.117185+05:30', '2026-10-28 16:33:04.117185+05:30', NULL, NULL, NULL, '2026-10-28 16:33:04.117185+05:30', '2026-10-28 16:33:04.117185+05:30', '2026-10-28 16:33:04.117185+05:30', '', '', '', '', 'E21FA92EFB2E76D8A866075D3FFCB2B68B25F13E777ACBE5926D5439CC5E2FE3');
INSERT INTO public.license_activations (id, license_id, company_id, device_name, mac_address, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint) VALUES (4, 6, 1, 'SANA', 'D8:B3:2F:05:1C:62', 'ACTIVE', '2026-10-29 12:50:41.896738+05:30', '2026-10-29 12:50:41.896738+05:30', NULL, NULL, NULL, '2026-10-29 12:50:41.896738+05:30', '2026-10-29 12:50:41.896738+05:30', '2026-10-29 12:50:41.896738+05:30', '4C4C4544-0043-3010-8043-B8C04F4E3234', '/8C0CN24/CNWSC004751ZC0/', '8C0CN24', '0000_0000_0000_0001_8CE3_8E10_0318_B6C1.', '1A60FA5A89758A7DA176E04D7C6A39607E72E11E37CD26E0DA391297EC4736E4');
INSERT INTO public.license_activations (id, license_id, company_id, device_name, mac_address, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint) VALUES (5, 8, 1, 'SANA', 'D8:B3:2F:05:1C:62', 'ACTIVE', '2026-10-29 12:53:29.330083+05:30', '2026-10-29 12:53:29.330083+05:30', NULL, NULL, NULL, '2026-10-29 12:53:29.330083+05:30', '2026-10-29 12:53:29.330083+05:30', '2026-10-29 12:53:29.330083+05:30', '4C4C4544-0043-3010-8043-B8C04F4E3234', '/8C0CN24/CNWSC004751ZC0/', '8C0CN24', '0000_0000_0000_0001_8CE3_8E10_0318_B6C1.', '1A60FA5A89758A7DA176E04D7C6A39607E72E11E37CD26E0DA391297EC4736E4');
INSERT INTO public.license_activations (id, license_id, company_id, device_name, mac_address, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint) VALUES (6, 9, 1, 'SANA', 'D8:B3:2F:05:1C:62', 'ACTIVE', '2026-10-29 15:42:19.55395+05:30', '2026-10-29 15:42:19.55395+05:30', NULL, NULL, NULL, '2026-10-29 15:42:19.55395+05:30', '2026-10-29 15:42:19.55395+05:30', '2026-10-29 15:42:19.55395+05:30', '', '', '', '', '1A60FA5A89758A7DA176E04D7C6A39607E72E11E37CD26E0DA391297EC4736E4');
INSERT INTO public.license_activations (id, license_id, company_id, device_name, mac_address, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint) VALUES (7, 13, 1, 'SANA', 'DA:B3:2F:05:1C:61', 'ACTIVE', '2026-11-03 10:21:23.092689+05:30', '2026-11-03 10:21:23.092689+05:30', NULL, NULL, NULL, '2026-11-03 10:21:23.092689+05:30', '2026-11-03 10:21:23.092689+05:30', '2026-11-03 10:21:23.092689+05:30', '4C4C4544-0043-3010-8043-B8C04F4E3234', '/8C0CN24/CNWSC004751ZC0/', '8C0CN24', '0000_0000_0000_0001_8CE3_8E10_0318_B6C1.', '1A5E4B897048D5617CD8EBA20352E2F72473A679119B1D768A1600483833C9F9');
INSERT INTO public.license_activations (id, license_id, company_id, device_name, mac_address, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint) VALUES (8, 19, 1, 'SANA', 'D8:B3:2F:05:1C:62', 'ACTIVE', '2026-11-04 21:28:54.218384+05:30', '2026-11-04 21:28:54.218384+05:30', NULL, NULL, NULL, '2026-11-04 21:28:54.218384+05:30', '2026-11-04 21:28:54.218384+05:30', '2026-11-04 21:28:54.218384+05:30', '', '', '', '', '1A60FA5A89758A7DA176E04D7C6A39607E72E11E37CD26E0DA391297EC4736E4');
INSERT INTO public.license_activations (id, license_id, company_id, device_name, mac_address, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint) VALUES (9, 22, 1, 'SANA', 'DA:B3:2F:05:1C:61', 'ACTIVE', '2026-11-05 16:09:17.118088+05:30', '2026-11-05 16:09:17.118088+05:30', NULL, NULL, NULL, '2026-11-05 16:09:17.118088+05:30', '2026-11-05 16:09:17.118088+05:30', '2026-11-05 16:09:17.118088+05:30', '4C4C4544-0043-3010-8043-B8C04F4E3234', '/8C0CN24/CNWSC004751ZC0/', '8C0CN24', '0000_0000_0000_0001_8CE3_8E10_0318_B6C1.', '1A5E4B897048D5617CD8EBA20352E2F72473A679119B1D768A1600483833C9F9');
INSERT INTO public.license_activations (id, license_id, company_id, device_name, mac_address, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint) VALUES (10, 28, 1, 'SANA', 'D8:B3:2F:05:1C:62', 'ACTIVE', '2026-11-18 10:33:35.200079+05:30', '2026-11-18 10:33:35.200079+05:30', NULL, NULL, NULL, '2026-11-18 10:33:35.200079+05:30', '2026-11-18 10:33:35.200079+05:30', '2026-11-18 10:33:35.200079+05:30', '', '', '', '', '1A60FA5A89758A7DA176E04D7C6A39607E72E11E37CD26E0DA391297EC4736E4');
INSERT INTO public.license_activations (id, license_id, company_id, device_name, mac_address, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint) VALUES (11, 28, 1, 'SANA', 'DA:B3:2F:05:1C:61', 'ACTIVE', '2026-12-01 17:26:20.990471+05:30', '2026-12-01 17:26:20.990471+05:30', NULL, NULL, NULL, '2026-12-01 17:26:20.990471+05:30', '2026-12-01 17:26:20.990471+05:30', '2026-12-01 17:26:20.990471+05:30', '4C4C4544-0043-3010-8043-B8C04F4E3234', '/8C0CN24/CNWSC004751ZC0/', '8C0CN24', '0000_0000_0000_0001_8CE3_8E10_0318_B6C1.', '1A5E4B897048D5617CD8EBA20352E2F72473A679119B1D768A1600483833C9F9');
INSERT INTO public.license_activations (id, license_id, company_id, device_name, mac_address, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint) VALUES (12, NULL, 1, 'SANA', '00:68:EB:BC:A0:85', 'ACTIVE', '2026-12-02 10:20:30.274163+05:30', '2026-12-02 10:20:30.274163+05:30', NULL, NULL, 'C:\temp\test.lic', '2026-12-02 10:20:30.274163+05:30', '2026-12-02 10:20:30.274163+05:30', '2026-12-02 10:20:30.274163+05:30', '8AD98685-FD1C-4E97-8EDE-413B706CC4A7', 'MB123', 'BIOS123', '0000_0000_0000_0001_AABB_CCDD_EEFF_0011.', '2E428B7280A7D4864C4FAC2D4779D06B2EB60766319B3B15076BE9A144A03D31');
INSERT INTO public.license_activations (id, license_id, company_id, device_name, mac_address, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint) VALUES (13, NULL, 1, 'SANA', '00:68:EB:BC:A0:85', 'ACTIVE', '2026-12-02 10:21:06.882225+05:30', '2026-12-02 10:21:06.882225+05:30', NULL, NULL, 'C:\temp\test.lic', '2026-12-02 10:21:06.882225+05:30', '2026-12-02 10:21:06.882225+05:30', '2026-12-02 10:21:06.882225+05:30', '8AD98685-FD1C-4E97-8EDE-413B706CC4A7', 'MB123', 'BIOS123', '0000_0000_0000_0001_AABB_CCDD_EEFF_0011.', '2E428B7280A7D4864C4FAC2D4779D06B2EB60766319B3B15076BE9A144A03D31');
INSERT INTO public.license_activations (id, license_id, company_id, device_name, mac_address, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint) VALUES (14, NULL, 1, 'SANA', 'DA:B3:2F:05:1C:61', 'ACTIVE', '2026-12-02 10:39:27.556711+05:30', '2026-12-02 10:39:27.556711+05:30', NULL, NULL, 'C:\temp\ed.lic', '2026-12-02 10:39:27.556711+05:30', '2026-12-02 10:39:27.556711+05:30', '2026-12-02 10:39:27.556711+05:30', '4C4C4544-0043-3010-8043-B8C04F4E3234', '/8C0CN24/CNWSC004751ZC0/', '8C0CN24', '0000_0000_0000_0001_8CE3_8E10_0318_B6C1.', '1A5E4B897048D5617CD8EBA20352E2F72473A679119B1D768A1600483833C9F9');
INSERT INTO public.license_activations (id, license_id, company_id, device_name, mac_address, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint) VALUES (15, 37, 1, 'SANA', 'DA:B3:2F:05:1C:61', 'ACTIVE', '2026-12-02 17:14:01.672275+05:30', '2026-12-02 17:14:01.672275+05:30', NULL, NULL, 'C:\Users\tejal\AppData\Roaming\3D Model Viewer\license.lic', '2026-12-02 17:14:01.672275+05:30', '2026-12-02 17:14:01.672275+05:30', '2026-12-02 17:14:01.672275+05:30', '4C4C4544-0043-3010-8043-B8C04F4E3234', '/8C0CN24/CNWSC004751ZC0/', '8C0CN24', '8CE3_8E10_0318_B6C1.', '1B95C93255EEE2AE34A00A0F3A3103986C44E25A6957CF500DB3AF1D992E4E99');


--
-- Data for Name: licenses; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.licenses (id, company_id, license_key, number_of_licenses, issue_date, expiry_date, is_suspended, suspension_reason, notes, created_at, updated_at, license_id, product_name, target_mac, fingerprint) VALUES (1, 1, 'TEST_KEY', 1, '2026-10-28', '2027-10-28', false, NULL, 'Test Note', '2026-10-28 16:24:35.32388+05:30', '2026-10-28 16:24:35.32388+05:30', '3D-MV-93775', '3D Model Viewer', 'DA:B3:2F:05:1C:61', 'FP_TEST');
INSERT INTO public.licenses (id, company_id, license_key, number_of_licenses, issue_date, expiry_date, is_suspended, suspension_reason, notes, created_at, updated_at, license_id, product_name, target_mac, fingerprint) VALUES (3, 1, 'ewogICJMaWNlbnNlSWQiOiAiM0QtTVYtOTM3NzUiLAogICJGaW5nZXJwcmludCI6ICJBM0Y5NEM3QTk0M0NCNjk1NjAwRjI2MEFFQTY4NkYxQTExODg1M0E3NTY0RDhFMzNEMjNGMTUzNzQzQzZDRjZFIiwKICAiU2hhMjU2Q2hlY2tzdW0iOiAiQTNGOTRDN0E5NDNDQjY5NTYwMEYyNjBBRUE2ODZGMUExMTg4NTNBNzU2NEQ4RTMzRDIzRjE1Mzc0M0M2Q0Y2RSIsCiAgIk1hY0FkZHJlc3MiOiAiREE6QjM6MkY6MDU6MUM6NjEiLAogICJQcm9kdWN0IjogIjNEIE1vZGVsIFZpZXdlciIsCiAgIkV4cGlyeSI6ICIyMDI3LTEwLTI4VDEwOjQ3OjA3Ljk5OTYyMloiLAogICJTaWduYXR1cmUiOiAiQzVhZUg4N1JyTDZxYWx6RUdFMFFMUHZDVUhxT1ZGMlhTa240d1B4cUNUTFk5N0RQUUZISmRMQ3pGVW5JYWc0M0NqTUU0RVZzZVoxenhnTkt1SFBBdjluUjR6eGFmZnk5QlJUQnlqajBOOFA2cXdSUFNWZ2RwM0l0d3NGbUl5KzkrY2xHNWVqbjhDSWF3VnRFSnZlaEdiVGVDcjF6UUtnd3hTTXl0eDBsYzhQUXRXeW9qc0liV3Q1M2Z6ZVM4OFpqK1RRaVZOMzcrTXFTL3hLVVdzVG9iK016dW1TZWp4b3hQUlVqYVlpa1JDT0NTYVVkZ0ZQWWNtVEpQR2hmOUdENEhUZ01SK2JqT1J5aStTR3V1N1c3MlBwczlsV0NpdXZLRGxYL01VZ3pUNklUVnRiOGhPWGVZdWV0UzlqdlFUSGtEaEd2bUMyY2RMMXFySFliS3RoUjV1alRKSmNlNW92U2t5VXhUdm9TMXZPWXM0dE5EaHlvenM4STFaTDJKeFpoMk1KMzJVb01tSm5jR0VwZDVka2NlazNUZU9ZK29JMkZxQUJUeXJnL0pnZHVIdWE2VFhHOS9EV0k3eXM5M3diQXB2T2Vlc3g1S2Q0dVJWU0lva1pmRUpQSHJENWFrTlU1eHdKQm1lMU15andOYmJ3YTBGYlN4ZHF5dzY2RmR5MmwiLAogICJDb21wYW55TmFtZSI6ICJDTVRJIiwKICAiQ29udGFjdE51bWJlciI6ICIrOTE3MjU5MjUwODM4IiwKICAiRW1haWxJZCI6ICJyYWRoYWNoYW5kdTIwMDFAZ21haWwuY29tIiwKICAiQ29tcGFueUFkZHJlc3MiOiAiRG9kZGFiaWRyZWthbGx1IG5hZ2FzYW5kcmFwb3N0IGJhbmdhbG9yZSIsCiAgIklzc3VlZERhdGUiOiAiMjAyNi0xMC0yOCAxMDo0NzowNyBVVEMiCn0=', 1, '2026-10-28', '2027-10-28', false, NULL, 'Activated for MAC DA:B3:2F:05:1C:61', '2026-10-28 16:26:47.120529+05:30', '2026-10-28 16:26:47.120529+05:30', '3D-MV-93775', '3D Model Viewer', 'DA:B3:2F:05:1C:61', 'A3F94C7A943CB695600F260AEA686F1A118853A7564D8E33D23F153743C6CF6E');
INSERT INTO public.licenses (id, company_id, license_key, number_of_licenses, issue_date, expiry_date, is_suspended, suspension_reason, notes, created_at, updated_at, license_id, product_name, target_mac, fingerprint) VALUES (5, 1, 'ewogICJMaWNlbnNlSWQiOiAiM0QtTVYtOTEyOTEiLAogICJGaW5nZXJwcmludCI6ICJFMjFGQTkyRUZCMkU3NkQ4QTg2NjA3NUQzRkZDQjJCNjhCMjVGMTNFNzc3QUNCRTU5MjZENTQzOUNDNUUyRkUzIiwKICAiU2hhMjU2Q2hlY2tzdW0iOiAiRTIxRkE5MkVGQjJFNzZEOEE4NjYwNzVEM0ZGQ0IyQjY4QjI1RjEzRTc3N0FDQkU1OTI2RDU0MzlDQzVFMkZFMyIsCiAgIk1hY0FkZHJlc3MiOiAiRDg6QjM6MkY6MDU6MUM6NjIiLAogICJQcm9kdWN0IjogIjNEIE1vZGVsIFZpZXdlciIsCiAgIkV4cGlyeSI6ICIyMDI3LTEwLTI4VDExOjAzOjAzLjkxMDU4OVoiLAogICJTaWduYXR1cmUiOiAiWSs5T1E1YW5CMW5SOXdoclM1QldYZ1drNmIycWtpM29hWHovUW9uSDJmd09pdEJOS3NucW9JbzYvRlB2aEoxSndkS0JFdWlYcnVIOHM0cDR2am1OaGNUNmk3MlFNMGdLK2ViSWRtVFhiK3A3OFVObEo4MVA2YmQ0VHpaSE8rTmlUNXZBaldDOXJSYWdWUlkvM3pmQ04xeFgweEZKbHEvL3JQaHpocnk4dHJaM2RYWG5uQi90a2JIU2dyL211eFU0WUNIekxyNzhOK25RNlhkYXBWczdRVGJERlpnUzVrZzV4TkZTVjhvd2srZ0d3OEhNL3RzUEhTVFlDdC9BRGtuZ0lUV3k3Y3l6WDVKelBFMGtablY3djRJVjUyUVptSU5uUGlYSGYrQlFkdG91UGl0OHhkUm1nZjBvOFgyd21zVzREc213UmJrb2hRZW01eHJhUWVWUC9hQ1UzNW05VlRyclJTeDZsRjc3Ynh5MkdseEpUT21CbUdmaEFSN0huVUlVbXU4bGZwTGRDaDIzR3JSR1RiR0VQcm1FVXpFWHVlTkdiTVdQK0swY1Z4ZTZJN0dxNnlLQnp4eGtNL1pwWUc2Tm1UOWxCblJyeWordWJTYms0T0pHVnkwVC9nN2huNmRPN1VRaDZqTit6NWVOVVNxNXVueFFkeXNzZy82eExUcHYiLAogICJDb21wYW55TmFtZSI6ICJDTVRJIiwKICAiQ29udGFjdE51bWJlciI6ICIrOTE3MjU5MjUwODM4IiwKICAiRW1haWxJZCI6ICJyYWRoYWNoYW5kdTIwMDFAZ21haWwuY29tIiwKICAiQ29tcGFueUFkZHJlc3MiOiAiRG9kZGFiaWRyZWthbGx1IG5hZ2FzYW5kcmFwb3N0IGJhbmdhbG9yZSIsCiAgIklzc3VlZERhdGUiOiAiMjAyNi0xMC0yOCAxMTowMzowMyBVVEMiCn0=', 1, '2026-10-28', '2027-10-28', false, NULL, 'Activated for MAC D8:B3:2F:05:1C:62', '2026-10-28 16:33:04.117185+05:30', '2026-10-28 16:33:04.117185+05:30', '3D-MV-91291', '3D Model Viewer', 'D8:B3:2F:05:1C:62', 'E21FA92EFB2E76D8A866075D3FFCB2B68B25F13E777ACBE5926D5439CC5E2FE3');
INSERT INTO public.licenses (id, company_id, license_key, number_of_licenses, issue_date, expiry_date, is_suspended, suspension_reason, notes, created_at, updated_at, license_id, product_name, target_mac, fingerprint) VALUES (6, 1, 'eyJMaWNlbnNlSWQiOiAiYTczYzljZDJmNzM3NTBkNTkyYmZlYjA0IiwgIkZpbmdlcnByaW50IjogIkIwREJEQzE0Q0UxNDAzOUQ3QUNERTk5NDZDNjVBQkMxQzMxNDdGMEY3MzZFMEJDMUExMThERjg2MTJGMzJGRTYiLCAiUHJvamVjdCI6ICJHYXVnZSBNYW5hZ2VtZW50IFNvZnR3YXJlICIsICJFeHBpcnkiOiAiMjAyNi0xMC0zMFQwNjoxMTozNC4xMDVaIiwgIlNpZ25hdHVyZSI6ICJpWWlwMnBFX2hUWVhySzk2U21UMm5jRlhUS2x5cGUwZmtSSkNmcTVLZU5adTZUTHdrcXZlMDFQLUR0X2t1NEYwbE5NTlpHRDBHOGM0Y1ZuNHNXX05BZyJ9', 1, '2026-10-29', '2026-10-30', false, NULL, 'Activated for MAC D8:B3:2F:05:1C:62', '2026-10-29 12:50:41.896738+05:30', '2026-10-29 12:50:41.896738+05:30', 'a73c9cd2f73750d592bfeb04', '3D Model Viewer', 'D8:B3:2F:05:1C:62', 'B0DBDC14CE14039D7ACDE9946C65ABC1C3147F0F736E0BC1A118DF8612F32FE6');
INSERT INTO public.licenses (id, company_id, license_key, number_of_licenses, issue_date, expiry_date, is_suspended, suspension_reason, notes, created_at, updated_at, license_id, product_name, target_mac, fingerprint) VALUES (8, 1, 'ewogICJMaWNlbnNlSWQiOiAiYTczYzljZDJmNzM3NTBkNTkyYmZlYjA0IiwKICAiRmluZ2VycHJpbnQiOiAiQjBEQkRDMTRDRTE0MDM5RDdBQ0RFOTk0NkM2NUFCQzFDMzE0N0YwRjczNkUwQkMxQTExOERGODYxMkYzMkZFNiIsCiAgIlByb2plY3QiOiAiR2F1Z2UgTWFuYWdlbWVudCBTb2Z0d2FyZSAiLAogICJFeHBpcnkiOiAiMjAyNi0xMC0zMFQwNjoxMTozNC4xMDVaIiwKICAiU2lnbmF0dXJlIjogImlZaXAycEVfaFRZWHJLOTZTbVQybmNGWFRLbHlwZTBma1JKQ2ZxNUtlTlp1NlRMd2txdmUwMVAtRHRfa3U0RjBsTk1OWkdEMEc4YzRjVm40c1dfTkFnIgp9', 1, '2026-10-29', '2026-10-30', false, NULL, 'Activated for MAC D8:B3:2F:05:1C:62', '2026-10-29 12:53:29.330083+05:30', '2026-10-29 12:53:29.330083+05:30', 'a73c9cd2f73750d592bfeb04', '3D Model Viewer', 'D8:B3:2F:05:1C:62', 'B0DBDC14CE14039D7ACDE9946C65ABC1C3147F0F736E0BC1A118DF8612F32FE6');
INSERT INTO public.licenses (id, company_id, license_key, number_of_licenses, issue_date, expiry_date, is_suspended, suspension_reason, notes, created_at, updated_at, license_id, product_name, target_mac, fingerprint) VALUES (9, 1, 'ewogICJMaWNlbnNlSWQiOiAiM0QtTVYtMTU1NDciLAogICJGaW5nZXJwcmludCI6ICIxQTYwRkE1QTg5NzU4QTdEQTE3NkUwNEQ3QzZBMzk2MDdFNzJFMTFFMzdDRDI2RTBEQTM5MTI5N0VDNDczNkU0IiwKICAiU2hhMjU2Q2hlY2tzdW0iOiAiMUE2MEZBNUE4OTc1OEE3REExNzZFMDREN0M2QTM5NjA3RTcyRTExRTM3Q0QyNkUwREEzOTEyOTdFQzQ3MzZFNCIsCiAgIk1hY0FkZHJlc3MiOiAiRDg6QjM6MkY6MDU6MUM6NjIiLAogICJQcm9kdWN0IjogIjNEIE1vZGVsIFZpZXdlciIsCiAgIkV4cGlyeSI6ICIyMDI3LTEwLTI5VDEwOjEyOjE5LjI4NzA3MVoiLAogICJTaWduYXR1cmUiOiAiVzFwbzFnV2FZOXNPcW9YU29NSzlyUkVsRjZSSnhySmhFclhlRmxGWFRwZlNOa3RxbmRZeGxRbEt4RGRBakE0cmFIbXUwMW1LOFI5d0ZoWGY2RUJ6SVoxRkI1N2x0V0RtclVEMUdWTi9ZbWVjR01kOUxLUW9lRmt1dmRhUXRGd2UrWFJEVXJjNFBubmd2RXFnMklyU0tydnJuR1JZR0tmN2l4d3hCaEVYL2RiS3ZzZGVOK092OHc5UVc0cTRsdlZrTU9yb1pYVUpjbHQwV2d3ZXc1ZHJWMVBlRTdvMUVOalFWWjRpQXNwUGkwZ3VlSk9NM3ZoVFNBOEN5SWNlc09JMDVlbmhSRnozOUNQUXdYZXkrOHN5WkUza1dRd3E0RkFienBIcnlwOG1sR0tYR0x6aUNBTmxnSnlJY0dMcXJQbmxyT2ZKbHo2YzV4YlNvdjVKR2JIMndGczRwTnA5OFhjVTlQVTdtZkltZG5tNkwvWXJYS2ZJQWRwOWVtVm1LMEZTYm04Ny9Cc2tZdXRJOWc0bEkxUHlhUDlGN0x6QzJudmFnOFU5UVFOMXZZT0FGNDBGQ2Y2N3pGUGJSdVQyWjBLeXFBLy9KbHoyUDd4NDBjb25zN0tMejNWVERzaTkzOUZhT3QwcHBxZmloVHBBRzF6cWU0VXVDNzJ3bEZGUStOcWIiLAogICJDb21wYW55TmFtZSI6ICJDTVRJIiwKICAiQ29udGFjdE51bWJlciI6ICIrOTE3MjU5MjUwODM4IiwKICAiRW1haWxJZCI6ICJyYWRoYWNoYW5kdTIwMDFAZ21haWwuY29tIiwKICAiQ29tcGFueUFkZHJlc3MiOiAiRG9kZGFiaWRyZWthbGx1IG5hZ2FzYW5kcmFwb3N0IGJhbmdhbG9yZSIsCiAgIklzc3VlZERhdGUiOiAiMjAyNi0xMC0yOSAxMDoxMjoxOSBVVEMiCn0=', 1, '2026-10-29', '2027-10-29', false, NULL, 'Activated for MAC D8:B3:2F:05:1C:62', '2026-10-29 15:42:19.55395+05:30', '2026-10-29 15:42:19.55395+05:30', '3D-MV-15547', '3D Model Viewer', 'D8:B3:2F:05:1C:62', '1A60FA5A89758A7DA176E04D7C6A39607E72E11E37CD26E0DA391297EC4736E4');
INSERT INTO public.licenses (id, company_id, license_key, number_of_licenses, issue_date, expiry_date, is_suspended, suspension_reason, notes, created_at, updated_at, license_id, product_name, target_mac, fingerprint) VALUES (13, 1, 'ewogICJMaWNlbnNlSWQiOiAiMTliYzk0MTA2MDI3MjAyYWM1MzRmOTJlIiwKICAiRmluZ2VycHJpbnQiOiAiMTVDQUU2MzgzMUE3QTAwNzNGMDQ3QjA4NzZCMUU3NDYxNjUxRkM2RTZFMUM3NjdEREFDMzY0NDMzNTIyQjMyNSIsCiAgIlByb2plY3QiOiAiUHJvbWF0cml4IiwKICAiRXhwaXJ5IjogIjIwMjYtMTEtMDRUMDQ6NTA6NDAuMDMwWiIsCiAgIlNpZ25hdHVyZSI6ICJaYzFiWW1iMWpidnFKRHRrWWN2SGhxeFItdmpqMGFUeXU1TElDbGVBZ05tYVpkS3JaaWwxWEYwUS1nWVlYMWt1R1ctbkdrUWczbGZIaUhLMkp6NkhDUSIKfQ==', 1, '2026-11-03', '2026-11-04', false, NULL, 'Activated for MAC DA:B3:2F:05:1C:61', '2026-11-03 10:21:23.092689+05:30', '2026-11-03 10:21:23.092689+05:30', '19bc94106027202ac534f92e', '3D Model Viewer', 'DA:B3:2F:05:1C:61', '15CAE63831A7A0073F047B0876B1E7461651FC6E6E1C767DDAC364433522B325');
INSERT INTO public.licenses (id, company_id, license_key, number_of_licenses, issue_date, expiry_date, is_suspended, suspension_reason, notes, created_at, updated_at, license_id, product_name, target_mac, fingerprint) VALUES (19, 1, 'ewogICJMaWNlbnNlSWQiOiAiM0QtTVYtODI2NjkiLAogICJGaW5nZXJwcmludCI6ICIxQTYwRkE1QTg5NzU4QTdEQTE3NkUwNEQ3QzZBMzk2MDdFNzJFMTFFMzdDRDI2RTBEQTM5MTI5N0VDNDczNkU0IiwKICAiU2hhMjU2Q2hlY2tzdW0iOiAiMUE2MEZBNUE4OTc1OEE3REExNzZFMDREN0M2QTM5NjA3RTcyRTExRTM3Q0QyNkUwREEzOTEyOTdFQzQ3MzZFNCIsCiAgIk1hY0FkZHJlc3MiOiAiRDg6QjM6MkY6MDU6MUM6NjIiLAogICJQcm9kdWN0IjogIjNEIE1vZGVsIFZpZXdlciIsCiAgIkV4cGlyeSI6ICIyMDI3LTExLTA0VDE1OjU4OjUzLjk2MzE3OFoiLAogICJTaWduYXR1cmUiOiAibU5zNzNlbVpmL0Z0N0JIb0c1OHJvZXVtaThnS015RXM1K0NjVVc5cUU2UmVBcUxWVVFZaUczY3R2eGo5Yk5KSHEreVpRbTcxNkczSzIxTmhXWEFaS2VsM1VzRUZndjJkdFRoblRFRWJoemVQbHhJbFhFbjEvRmQ0UWVpSEE0Y010ZVVoVXNJN1pGSk94bWxzM2paUUF5TUNBdGlsV0FRN0ZJU2ZTemJwSmZmS3VVV3hXYkphWTVsSDF0MzQ0bkVsQTlHN3JPKzBkdEZWYW9LdEw2NUtLTDJwLzkwYzJBNzRZa05wNlN3c0pLZ1F0dzBTTFpkb0RBLzZrS1o5Zk95RngrZk5ZaEdUV3VOZE5tYWIrY1JxZ0FxWlBjVms4bzZ5MXlpZjViRzF6dytQQWM5TWdKQXJSQ2dmT2tIZFd5UHJBNlc3N0gwRVZtVko4WDhVT25mYklQeDdaZ2lLK3BZeDlleEFCajdEeTNXRXBVbGZOSTM5UHlxWVQrQm1BY1o0WHd1YU9PRjF1QVZrbE51MXRmTENrakNNN2l4c3UzbWRnSnROeHhVMEEvTmhtanZLb21aTnlHa3AxVEZmUitabHB4L2RYOGV5dlFQb3ZjbEFCdHNRYllqYmVCam1DN1BNWGZBNlV5U21Zc291SE5MMXVxSU9GWVJ0TVNBaTNRT0kiLAogICJDb21wYW55TmFtZSI6ICJDTVRJIiwKICAiQ29udGFjdE51bWJlciI6ICIrOTE3MjU5MjUwODM4IiwKICAiRW1haWxJZCI6ICJyYWRoYWNoYW5kdTIwMDFAZ21haWwuY29tIiwKICAiQ29tcGFueUFkZHJlc3MiOiAiRG9kZGFiaWRyZWthbGx1IG5hZ2FzYW5kcmFwb3N0IGJhbmdhbG9yZSIsCiAgIklzc3VlZERhdGUiOiAiMjAyNi0xMS0wNCAxNTo1ODo1MyBVVEMiCn0=', 1, '2026-11-04', '2027-11-04', false, NULL, 'Activated for MAC D8:B3:2F:05:1C:62', '2026-11-04 21:28:54.218384+05:30', '2026-11-04 21:28:54.218384+05:30', '3D-MV-82669', '3D Model Viewer', 'D8:B3:2F:05:1C:62', '1A60FA5A89758A7DA176E04D7C6A39607E72E11E37CD26E0DA391297EC4736E4');
INSERT INTO public.licenses (id, company_id, license_key, number_of_licenses, issue_date, expiry_date, is_suspended, suspension_reason, notes, created_at, updated_at, license_id, product_name, target_mac, fingerprint) VALUES (22, 1, 'ewogICJMaWNlbnNlSWQiOiAiM2MxNDEwZjMwYzI5ZWVkNTI0OGFjMzJmIiwKICAiRmluZ2VycHJpbnQiOiAiMDZGMjgwQjk2QjI3NkVDODZEMkQzODRFOEYwQkVFRDJGQzI1NDhCMEMzN0JEOTBFMzIxNjFFNjNCQzZBNERCOCIsCiAgIlByb2plY3QiOiAiR2F1Z2UgTWFuYWdlbWVudCBTb2Z0d2FyZSAiLAogICJFeHBpcnkiOiAiMjAyNi0xMS0wNlQxMDozODowNC42NzZaIiwKICAiU2lnbmF0dXJlIjogIlZCOWdXeWdUYUUxZkpJNDdRVTJZUjMtQTd0dEh1ekpLbG5PdFlhLVhndzZpTkFaLVlLOHIyOE1ZMHB5NDBFNTFOekpFVVdvc0FfaGx2OXV1eE03dUN3Igp9', 1, '2026-11-05', '2026-11-06', false, NULL, 'Activated for MAC DA:B3:2F:05:1C:61', '2026-11-05 16:09:17.118088+05:30', '2026-11-05 16:09:17.118088+05:30', '3c1410f30c29eed5248ac32f', '3D Model Viewer', 'DA:B3:2F:05:1C:61', '06F280B96B276EC86D2D384E8F0BEED2FC2548B0C37BD90E32161E63BC6A4DB8');
INSERT INTO public.licenses (id, company_id, license_key, number_of_licenses, issue_date, expiry_date, is_suspended, suspension_reason, notes, created_at, updated_at, license_id, product_name, target_mac, fingerprint) VALUES (28, 1, 'ewogICJMaWNlbnNlSWQiOiAiM0QtTVYtMjgxOTQiLAogICJGaW5nZXJwcmludCI6ICIxQTYwRkE1QTg5NzU4QTdEQTE3NkUwNEQ3QzZBMzk2MDdFNzJFMTFFMzdDRDI2RTBEQTM5MTI5N0VDNDczNkU0IiwKICAiU2hhMjU2Q2hlY2tzdW0iOiAiMUE2MEZBNUE4OTc1OEE3REExNzZFMDREN0M2QTM5NjA3RTcyRTExRTM3Q0QyNkUwREEzOTEyOTdFQzQ3MzZFNCIsCiAgIk1hY0FkZHJlc3MiOiAiRDg6QjM6MkY6MDU6MUM6NjIiLAogICJQcm9kdWN0IjogIjNEIE1vZGVsIFZpZXdlciIsCiAgIkV4cGlyeSI6ICIyMDI3LTExLTE4VDA1OjAzOjM0Ljk2ODk5NVoiLAogICJTaWduYXR1cmUiOiAiSkZDcXVVeWtMdGdtb3hvT3luTldiTk92ZXJobWJuVDdwcjVlaTU0UXVtbzFxRHpRNnlVT0c3RnZ0YWd1YmxGN2cyMkw0RDhDME5KQVV3c1FQaCt1bGYwWkR4TnVxTnZJZmtzbUN4NUcwb040cmxmT0F5L2hCYlgzTXlOdVhxOWd5ZUhhNERYWmZHTHVxcEZvOExsNkNsU3JmZmRaaDZlbkdQc0p1aTVlNXhtSXR3S0dlak5wT3lrSFltWG1wQ0ExeXEzT3pTTndRODNQZzRvNnh3cjdBUmZxaVgyVFRlaWFoc1I0QnRwVnkxWDI5Y0RuT3lieUgwU205K1JjQUJXQ2l2d3QwM0Frb3FHWEtSOEdLU1YwRlNtMDhDTmtRUzhQNEFnbU14d1pvYW1BYmFWRDdyRjRkUXZLWEowRGxsMUxSZlpNT3BIY0NQc1o4enN6alRYRUNTcmh0VnBqd05vY2VhR2VKdkJSL2k5eWNrRjF2Ri82QjB1dUV3YjVyL05BM3hGK2Jyc21OdEhOWVRENDVwWVdQa3pFcEZkRU9EN3d2THhTbC9GTVVFSGlaV2ROQ3hkOGRuWDJuNEhTVFhtOGJxdk8xOXczdTlVb3I2M1dvNmc1TzIzSmtwN3JVMTE2U2xIaGRyQ0NZeEYrNlAzNUxIL3hkNEYwNnBXSXhyeEsiLAogICJDb21wYW55TmFtZSI6ICJDTVRJIiwKICAiQ29udGFjdE51bWJlciI6ICIrOTE3MjU5MjUwODM4IiwKICAiRW1haWxJZCI6ICJyYWRoYWNoYW5kdTIwMDFAZ21haWwuY29tIiwKICAiQ29tcGFueUFkZHJlc3MiOiAiRG9kZGFiaWRyZWthbGx1IG5hZ2FzYW5kcmFwb3N0IGJhbmdhbG9yZSIsCiAgIklzc3VlZERhdGUiOiAiMjAyNi0xMS0xOCAwNTowMzozNCBVVEMiCn0=', 1, '2026-11-18', '2027-11-18', false, NULL, 'Re-activated for MAC D8:B3:2F:05:1C:62', '2026-11-18 10:33:35.200079+05:30', '2026-12-01 17:26:20.990471+05:30', '3D-MV-28194', '3D Model Viewer', 'D8:B3:2F:05:1C:62', '1A60FA5A89758A7DA176E04D7C6A39607E72E11E37CD26E0DA391297EC4736E4');
INSERT INTO public.licenses (id, company_id, license_key, number_of_licenses, issue_date, expiry_date, is_suspended, suspension_reason, notes, created_at, updated_at, license_id, product_name, target_mac, fingerprint) VALUES (37, 1, 'ewogICJMaWNlbnNlSWQiOiAiM0QtTVYtNDU1ODAiLAogICJGaW5nZXJwcmludCI6ICIxQjk1QzkzMjU1RUVFMkFFMzRBMDBBMEYzQTMxMDM5ODZDNDRFMjVBNjk1N0NGNTAwREIzQUYxRDk5MkU0RTk5IiwKICAiUHJvZHVjdCI6ICIzRCBNb2RlbCBWaWV3ZXIiLAogICJFeHBpcnkiOiAiMjAyNy0xMi0wMlQxMTo0Mjo0Ny4zOTA2NjJaIiwKICAiTWFjQWRkcmVzcyI6ICJEQUIzMkYwNTFDNjEiLAogICJTeXN0ZW1VdWlkIjogIjRDNEM0NTQ0LTAwNDMtMzAxMC04MDQzLUI4QzA0RjRFMzIzNCIsCiAgIk1vdGhlcmJvYXJkU2VyaWFsIjogIi84QzBDTjI0L0NOV1NDMDA0NzUxWkMwLyIsCiAgIkJpb3NTZXJpYWwiOiAiOEMwQ04yNCIsCiAgIkRpc2tTZXJpYWwiOiAiOENFM184RTEwXzAzMThfQjZDMS4iLAogICJTaWduYXR1cmUiOiAiZnBmOEZPTERMaEUtZTNQS3lNejk4V3FHb0dodG9aSEdiX0liOUlSUGFZZ0FuWFYzN3piS2JpM1JfUDRBTGxqUXJGVHllZm56RmhwYkU4cGlKWFVCRFEiCn0=', 1, '2026-12-02', '2027-12-02', false, NULL, 'Activated for MAC DAB32F051C61', '2026-12-02 17:14:01.672275+05:30', '2026-12-02 17:14:01.672275+05:30', '3D-MV-45580', '3D Model Viewer', 'DAB32F051C61', '1B95C93255EEE2AE34A00A0F3A3103986C44E25A6957CF500DB3AF1D992E4E99');


--
-- Data for Name: login_logs; Type: TABLE DATA; Schema: public; Owner: -
--



--
-- Data for Name: software_versions; Type: TABLE DATA; Schema: public; Owner: -
--



--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.users (id, name, email, password_hash, role, is_active, created_at, updated_at) VALUES (1, 'Administrator', 'admin@lms.com', '$2b$12$tIrkvpSJcko2M.1tvHy6SeDa98APdwDcx.T5byo33ZcQ2MwLtM97a', 'ADMIN', true, '2026-10-13 10:20:50.232933+05:30', '2026-10-13 10:20:50.232933+05:30');


--
-- Name: companies_id_seq; Type: SEQUENCE SET; Schema: LMS_schema; Owner: -
--

SELECT pg_catalog.setval('"LMS_schema".companies_id_seq', 1, false);


--
-- Name: license_activations_id_seq; Type: SEQUENCE SET; Schema: LMS_schema; Owner: -
--

SELECT pg_catalog.setval('"LMS_schema".license_activations_id_seq', 1, false);


--
-- Name: licenses_id_seq; Type: SEQUENCE SET; Schema: LMS_schema; Owner: -
--

SELECT pg_catalog.setval('"LMS_schema".licenses_id_seq', 1, false);


--
-- Name: companies_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.companies_id_seq', 1, true);


--
-- Name: license_activations_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.license_activations_id_seq', 15, true);


--
-- Name: licenses_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.licenses_id_seq', 37, true);


--
-- Name: login_logs_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.login_logs_id_seq', 1, false);


--
-- Name: software_versions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.software_versions_id_seq', 1, false);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.users_id_seq', 1, true);


--
-- Name: companies companies_company_id_key; Type: CONSTRAINT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".companies
    ADD CONSTRAINT companies_company_id_key UNIQUE (company_id);


--
-- Name: companies companies_pkey; Type: CONSTRAINT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".companies
    ADD CONSTRAINT companies_pkey PRIMARY KEY (id);


--
-- Name: license_activations license_activations_pkey; Type: CONSTRAINT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".license_activations
    ADD CONSTRAINT license_activations_pkey PRIMARY KEY (id);


--
-- Name: licenses licenses_pkey; Type: CONSTRAINT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".licenses
    ADD CONSTRAINT licenses_pkey PRIMARY KEY (id);


--
-- Name: companies companies_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.companies
    ADD CONSTRAINT companies_pkey PRIMARY KEY (id);


--
-- Name: license_activations license_activations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.license_activations
    ADD CONSTRAINT license_activations_pkey PRIMARY KEY (id);


--
-- Name: licenses licenses_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.licenses
    ADD CONSTRAINT licenses_pkey PRIMARY KEY (id);


--
-- Name: login_logs login_logs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.login_logs
    ADD CONSTRAINT login_logs_pkey PRIMARY KEY (id);


--
-- Name: software_versions software_versions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.software_versions
    ADD CONSTRAINT software_versions_pkey PRIMARY KEY (id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: ix_companies_company_id; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_companies_company_id ON public.companies USING btree (company_id);


--
-- Name: ix_companies_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_companies_id ON public.companies USING btree (id);


--
-- Name: ix_license_activations_company_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_license_activations_company_id ON public.license_activations USING btree (company_id);


--
-- Name: ix_license_activations_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_license_activations_id ON public.license_activations USING btree (id);


--
-- Name: ix_license_activations_license_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_license_activations_license_id ON public.license_activations USING btree (license_id);


--
-- Name: ix_licenses_company_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_licenses_company_id ON public.licenses USING btree (company_id);


--
-- Name: ix_licenses_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_licenses_id ON public.licenses USING btree (id);


--
-- Name: ix_licenses_license_key; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_licenses_license_key ON public.licenses USING btree (license_key);


--
-- Name: ix_login_logs_company_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_login_logs_company_id ON public.login_logs USING btree (company_id);


--
-- Name: ix_login_logs_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_login_logs_id ON public.login_logs USING btree (id);


--
-- Name: ix_software_versions_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_software_versions_id ON public.software_versions USING btree (id);


--
-- Name: ix_users_email; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_users_email ON public.users USING btree (email);


--
-- Name: ix_users_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_users_id ON public.users USING btree (id);


--
-- Name: license_activations license_activations_company_id_fkey; Type: FK CONSTRAINT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".license_activations
    ADD CONSTRAINT license_activations_company_id_fkey FOREIGN KEY (company_id) REFERENCES "LMS_schema".companies(id) ON DELETE CASCADE;


--
-- Name: license_activations license_activations_license_id_fkey; Type: FK CONSTRAINT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".license_activations
    ADD CONSTRAINT license_activations_license_id_fkey FOREIGN KEY (license_id) REFERENCES "LMS_schema".licenses(id) ON DELETE CASCADE;


--
-- Name: licenses licenses_company_id_fkey; Type: FK CONSTRAINT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".licenses
    ADD CONSTRAINT licenses_company_id_fkey FOREIGN KEY (company_id) REFERENCES "LMS_schema".companies(id) ON DELETE CASCADE;


--
-- Name: license_activations license_activations_company_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.license_activations
    ADD CONSTRAINT license_activations_company_id_fkey FOREIGN KEY (company_id) REFERENCES public.companies(id) ON DELETE CASCADE;


--
-- Name: license_activations license_activations_license_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.license_activations
    ADD CONSTRAINT license_activations_license_id_fkey FOREIGN KEY (license_id) REFERENCES public.licenses(id) ON DELETE SET NULL;


--
-- Name: licenses licenses_company_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.licenses
    ADD CONSTRAINT licenses_company_id_fkey FOREIGN KEY (company_id) REFERENCES public.companies(id) ON DELETE CASCADE;


--
-- Name: login_logs login_logs_company_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.login_logs
    ADD CONSTRAINT login_logs_company_id_fkey FOREIGN KEY (company_id) REFERENCES public.companies(id) ON DELETE CASCADE;


--
-- Name: login_logs login_logs_license_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.login_logs
    ADD CONSTRAINT login_logs_license_id_fkey FOREIGN KEY (license_id) REFERENCES public.licenses(id) ON DELETE SET NULL;


--
-- Name: login_logs login_logs_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.login_logs
    ADD CONSTRAINT login_logs_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE SET NULL;


--
-- PostgreSQL database dump complete
--

\unrestrict nL5SMg8ry838DanjNE4Hw2gTP9hSIWA8OFRM4IUnvlsQGnbjRobc08e77QxLhbT

