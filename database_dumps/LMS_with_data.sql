--
-- PostgreSQL database dump
--

\restrict KYBJ44wqMSSREpPdhXmecduv0RPZ2lGlcRaGcbjs7N890n5r6G18xwY9NVv3jBj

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

DROP DATABASE IF EXISTS "LMS";
--
-- Name: LMS; Type: DATABASE; Schema: -; Owner: -
--

CREATE DATABASE "LMS" WITH TEMPLATE = template0 ENCODING = 'UTF8' LOCALE_PROVIDER = libc LOCALE = 'English_India.1252';


\unrestrict KYBJ44wqMSSREpPdhXmecduv0RPZ2lGlcRaGcbjs7N890n5r6G18xwY9NVv3jBj
\connect "LMS"
\restrict KYBJ44wqMSSREpPdhXmecduv0RPZ2lGlcRaGcbjs7N890n5r6G18xwY9NVv3jBj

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
-- Data for Name: companies; Type: TABLE DATA; Schema: LMS_schema; Owner: -
--

INSERT INTO "LMS_schema".companies (id, company_id, company_name, supervisor_name, supervisor_email, supervisor_phone, logo_path, created_at, updated_at) VALUES (1, 'COMP-CMTITEAM', 'CMTI Team', 'CMTI Team Admin', 'radhachandu2001@gmail.com', '+917259250838', NULL, '2026-12-03 09:37:59.009479+05:30', '2026-12-03 09:40:24.989279+05:30');
INSERT INTO "LMS_schema".companies (id, company_id, company_name, supervisor_name, supervisor_email, supervisor_phone, logo_path, created_at, updated_at) VALUES (2, 'COMP-CMTI', 'CMTI', 'CMTI Admin', 'radhachandu2001@gmail.com', '+917259250838', NULL, '2026-12-03 09:38:00.802034+05:30', '2026-12-18 16:26:29.789457+05:30');


--
-- Data for Name: license_activations; Type: TABLE DATA; Schema: LMS_schema; Owner: -
--

INSERT INTO "LMS_schema".license_activations (id, license_id, company_id, device_name, mac_address, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at) VALUES (34, 32, 2, 'SANA', '00:FF:DD:80:82:5F', '4C4C4544-0043-3010-8043-B8C04F4E3234', '/8C0CN24/CNWSC004751ZC0/', '8C0CN24', '2384871131568499074,8CE3_8E10_0318_B6C1.', '10D6085A8B005DAB698845CEA2CE93A068C4F3E2B3F057D5B91FCD461BFB919E', 'ACTIVE', '2026-12-18 16:26:29.789457+05:30', '2026-12-22 12:30:31.650595+05:30', NULL, NULL, 'C:\Users\tejal\AppData\Roaming\3D Model Viewer\license.lic', '2026-12-18 16:26:29.789457+05:30', '2026-12-18 16:26:29.789457+05:30', '2026-12-22 12:30:31.650595+05:30');
INSERT INTO "LMS_schema".license_activations (id, license_id, company_id, device_name, mac_address, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at) VALUES (9, 7, 2, 'SANA', 'DA:B3:2F:05:1C:61', '4C4C4544-0043-3010-8043-B8C04F4E3234', '/8C0CN24/CNWSC004751ZC0/', '8C0CN24', '8CE3_8E10_0318_B6C1.', '1B95C93255EEE2AE34A00A0F3A3103986C44E25A6957CF500DB3AF1D992E4E99', 'DEACTIVATED', '2026-12-03 09:47:27.176786+05:30', '2026-12-17 12:46:32.912984+05:30', '2026-12-17 12:46:33.822137+05:30', NULL, 'C:\Users\tejal\AppData\Roaming\3D Model Viewer\license.lic', '2026-12-03 09:47:27.176786+05:30', '2026-12-03 09:47:27.176786+05:30', '2026-12-17 12:46:33.822137+05:30');


--
-- Data for Name: licenses; Type: TABLE DATA; Schema: LMS_schema; Owner: -
--

INSERT INTO "LMS_schema".licenses (id, company_id, license_key, license_id, product_name, target_mac, fingerprint, number_of_licenses, issue_date, expiry_date, is_suspended, suspension_reason, notes, created_at, updated_at) VALUES (7, 2, 'ewogICJMaWNlbnNlSWQiOiAiZDczZWQ3ZDc5MWQ4YTU1MmI0ZGM4MWYwIiwKICAiRmluZ2VycHJpbnQiOiAiODMyQ0ZCNEMwQkI2ODk3MkUxQjRCOTE4QUYxRTgzOTBBQjczRUEwQjU5REUxOEJGMDAzMzQwNDIzODQwMzE5MiIsCiAgIlByb2plY3QiOiAiMy1EIE1vZGVsIFZpZXdlciAiLAogICJFeHBpcnkiOiAiMjAyNi0xMi0wNFQwNDoxNTo0My4yNzZaIiwKICAiU2lnbmF0dXJlIjogIk5GZDZVZXAycjJPSGZTOTVWUWFGRDZCTlhzUW0yY2kweFBhdVJ5VmZ0eW9nd0FWc3NqOUo2RENZNV8yUUhCY1lRMVc4cS1hUmJnc0FqOTZXekFYUURnIgp9', 'd73ed7d791d8a552b4dc81f0', '3-D Model Viewer', 'DA:B3:2F:05:1C:61', '832CFB4C0BB68972E1B4B918AF1E8390AB73EA0B59DE18BF0033404238403192', 1, '2026-12-03', '2026-12-04', false, NULL, 'Activated by SANA (DA:B3:2F:05:1C:61)', '2026-12-03 09:47:27.176786+05:30', '2026-12-03 09:47:27.176786+05:30');
INSERT INTO "LMS_schema".licenses (id, company_id, license_key, license_id, product_name, target_mac, fingerprint, number_of_licenses, issue_date, expiry_date, is_suspended, suspension_reason, notes, created_at, updated_at) VALUES (32, 2, 'ewogICJMaWNlbnNlSWQiOiAiZmUxODhjNjVhYWViMWVjNGE0YzBiZGViIiwKICAiRmluZ2VycHJpbnQiOiAiMjBBRjZGNEQyNDY5RUIwQTA3MjkyQ0UyRUFDRUEzRTFBODM0OEJENUM2MUM5QjY5OUIyRjhENzQ5QTlDNjRFMyIsCiAgIlByb2plY3QiOiAiM2QiLAogICJFeHBpcnkiOiAiMjAyNi0xMi0xOVQxMDo0OTo1NC4xMjdaIiwKICAiU2lnbmF0dXJlIjogInJiWnNVZjdHeE1KX0ExYUI0Q09zeDZxRE1SQUJsd3ZlbDVCVnVkaUllMEY1MDZDZGVhMFQzMnllY2RsNlpDLWdSbEh2a1lJcS01cHlqWWFzZVBPakJRIgp9', 'fe188c65aaeb1ec4a4c0bdeb', '3d', '00:FF:DD:80:82:5F', '20AF6F4D2469EB0A07292CE2EACEA3E1A8348BD5C61C9B699B2F8D749A9C64E3', 1, '2026-12-18', '2026-12-19', false, NULL, 'Activated by SANA (00:FF:DD:80:82:5F)', '2026-12-18 16:26:29.789457+05:30', '2026-12-18 16:26:29.789457+05:30');


--
-- Name: companies_id_seq; Type: SEQUENCE SET; Schema: LMS_schema; Owner: -
--

SELECT pg_catalog.setval('"LMS_schema".companies_id_seq', 2, true);


--
-- Name: license_activations_id_seq; Type: SEQUENCE SET; Schema: LMS_schema; Owner: -
--

SELECT pg_catalog.setval('"LMS_schema".license_activations_id_seq', 34, true);


--
-- Name: licenses_id_seq; Type: SEQUENCE SET; Schema: LMS_schema; Owner: -
--

SELECT pg_catalog.setval('"LMS_schema".licenses_id_seq', 32, true);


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
-- PostgreSQL database dump complete
--

\unrestrict KYBJ44wqMSSREpPdhXmecduv0RPZ2lGlcRaGcbjs7N890n5r6G18xwY9NVv3jBj

