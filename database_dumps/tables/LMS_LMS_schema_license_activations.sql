--
-- PostgreSQL database dump
--

\restrict FCcHPmpY6cMsnUsCBOBt2F1kqUuwS3TFlbsbaChN67kgsmmteZ6RWovXsb8Eo9r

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

ALTER TABLE IF EXISTS ONLY "LMS_schema".license_activations DROP CONSTRAINT IF EXISTS license_activations_license_id_fkey;
ALTER TABLE IF EXISTS ONLY "LMS_schema".license_activations DROP CONSTRAINT IF EXISTS license_activations_company_id_fkey;
ALTER TABLE IF EXISTS ONLY "LMS_schema".license_activations DROP CONSTRAINT IF EXISTS license_activations_pkey;
ALTER TABLE IF EXISTS "LMS_schema".license_activations ALTER COLUMN id DROP DEFAULT;
DROP SEQUENCE IF EXISTS "LMS_schema".license_activations_id_seq;
DROP TABLE IF EXISTS "LMS_schema".license_activations;
SET default_tablespace = '';

SET default_table_access_method = heap;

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
-- Name: license_activations id; Type: DEFAULT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".license_activations ALTER COLUMN id SET DEFAULT nextval('"LMS_schema".license_activations_id_seq'::regclass);


--
-- Data for Name: license_activations; Type: TABLE DATA; Schema: LMS_schema; Owner: -
--

INSERT INTO "LMS_schema".license_activations (id, license_id, company_id, device_name, mac_address, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at) VALUES (34, 32, 2, 'SANA', '00:FF:DD:80:82:5F', '4C4C4544-0043-3010-8043-B8C04F4E3234', '/8C0CN24/CNWSC004751ZC0/', '8C0CN24', '2384871131568499074,8CE3_8E10_0318_B6C1.', '10D6085A8B005DAB698845CEA2CE93A068C4F3E2B3F057D5B91FCD461BFB919E', 'ACTIVE', '2026-12-18 16:26:29.789457+05:30', '2026-12-22 12:30:31.650595+05:30', NULL, NULL, 'C:\Users\tejal\AppData\Roaming\3D Model Viewer\license.lic', '2026-12-18 16:26:29.789457+05:30', '2026-12-18 16:26:29.789457+05:30', '2026-12-22 12:30:31.650595+05:30');
INSERT INTO "LMS_schema".license_activations (id, license_id, company_id, device_name, mac_address, system_uuid, motherboard_serial, bios_serial, disk_serial, fingerprint, status, activation_date, last_seen, deactivated_at, rejection_reason, license_file_path, submitted_at, created_at, updated_at) VALUES (9, 7, 2, 'SANA', 'DA:B3:2F:05:1C:61', '4C4C4544-0043-3010-8043-B8C04F4E3234', '/8C0CN24/CNWSC004751ZC0/', '8C0CN24', '8CE3_8E10_0318_B6C1.', '1B95C93255EEE2AE34A00A0F3A3103986C44E25A6957CF500DB3AF1D992E4E99', 'DEACTIVATED', '2026-12-03 09:47:27.176786+05:30', '2026-12-17 12:46:32.912984+05:30', '2026-12-17 12:46:33.822137+05:30', NULL, 'C:\Users\tejal\AppData\Roaming\3D Model Viewer\license.lic', '2026-12-03 09:47:27.176786+05:30', '2026-12-03 09:47:27.176786+05:30', '2026-12-17 12:46:33.822137+05:30');


--
-- Name: license_activations_id_seq; Type: SEQUENCE SET; Schema: LMS_schema; Owner: -
--

SELECT pg_catalog.setval('"LMS_schema".license_activations_id_seq', 34, true);


--
-- Name: license_activations license_activations_pkey; Type: CONSTRAINT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".license_activations
    ADD CONSTRAINT license_activations_pkey PRIMARY KEY (id);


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
-- PostgreSQL database dump complete
--

\unrestrict FCcHPmpY6cMsnUsCBOBt2F1kqUuwS3TFlbsbaChN67kgsmmteZ6RWovXsb8Eo9r

