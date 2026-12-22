--
-- PostgreSQL database dump
--

\restrict mff07pzImOt7XfmRban3cCcHDMO8BVoVcpqfJFjXyAcYidYlgxtLOGkE8AVYmiB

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

ALTER TABLE IF EXISTS ONLY "LMS_schema".licenses DROP CONSTRAINT IF EXISTS licenses_company_id_fkey;
ALTER TABLE IF EXISTS ONLY "LMS_schema".licenses DROP CONSTRAINT IF EXISTS licenses_pkey;
ALTER TABLE IF EXISTS "LMS_schema".licenses ALTER COLUMN id DROP DEFAULT;
DROP SEQUENCE IF EXISTS "LMS_schema".licenses_id_seq;
DROP TABLE IF EXISTS "LMS_schema".licenses;
SET default_tablespace = '';

SET default_table_access_method = heap;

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
-- Name: licenses id; Type: DEFAULT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".licenses ALTER COLUMN id SET DEFAULT nextval('"LMS_schema".licenses_id_seq'::regclass);


--
-- Data for Name: licenses; Type: TABLE DATA; Schema: LMS_schema; Owner: -
--

INSERT INTO "LMS_schema".licenses (id, company_id, license_key, license_id, product_name, target_mac, fingerprint, number_of_licenses, issue_date, expiry_date, is_suspended, suspension_reason, notes, created_at, updated_at) VALUES (7, 2, 'ewogICJMaWNlbnNlSWQiOiAiZDczZWQ3ZDc5MWQ4YTU1MmI0ZGM4MWYwIiwKICAiRmluZ2VycHJpbnQiOiAiODMyQ0ZCNEMwQkI2ODk3MkUxQjRCOTE4QUYxRTgzOTBBQjczRUEwQjU5REUxOEJGMDAzMzQwNDIzODQwMzE5MiIsCiAgIlByb2plY3QiOiAiMy1EIE1vZGVsIFZpZXdlciAiLAogICJFeHBpcnkiOiAiMjAyNi0xMi0wNFQwNDoxNTo0My4yNzZaIiwKICAiU2lnbmF0dXJlIjogIk5GZDZVZXAycjJPSGZTOTVWUWFGRDZCTlhzUW0yY2kweFBhdVJ5VmZ0eW9nd0FWc3NqOUo2RENZNV8yUUhCY1lRMVc4cS1hUmJnc0FqOTZXekFYUURnIgp9', 'd73ed7d791d8a552b4dc81f0', '3-D Model Viewer', 'DA:B3:2F:05:1C:61', '832CFB4C0BB68972E1B4B918AF1E8390AB73EA0B59DE18BF0033404238403192', 1, '2026-12-03', '2026-12-04', false, NULL, 'Activated by SANA (DA:B3:2F:05:1C:61)', '2026-12-03 09:47:27.176786+05:30', '2026-12-03 09:47:27.176786+05:30');
INSERT INTO "LMS_schema".licenses (id, company_id, license_key, license_id, product_name, target_mac, fingerprint, number_of_licenses, issue_date, expiry_date, is_suspended, suspension_reason, notes, created_at, updated_at) VALUES (32, 2, 'ewogICJMaWNlbnNlSWQiOiAiZmUxODhjNjVhYWViMWVjNGE0YzBiZGViIiwKICAiRmluZ2VycHJpbnQiOiAiMjBBRjZGNEQyNDY5RUIwQTA3MjkyQ0UyRUFDRUEzRTFBODM0OEJENUM2MUM5QjY5OUIyRjhENzQ5QTlDNjRFMyIsCiAgIlByb2plY3QiOiAiM2QiLAogICJFeHBpcnkiOiAiMjAyNi0xMi0xOVQxMDo0OTo1NC4xMjdaIiwKICAiU2lnbmF0dXJlIjogInJiWnNVZjdHeE1KX0ExYUI0Q09zeDZxRE1SQUJsd3ZlbDVCVnVkaUllMEY1MDZDZGVhMFQzMnllY2RsNlpDLWdSbEh2a1lJcS01cHlqWWFzZVBPakJRIgp9', 'fe188c65aaeb1ec4a4c0bdeb', '3d', '00:FF:DD:80:82:5F', '20AF6F4D2469EB0A07292CE2EACEA3E1A8348BD5C61C9B699B2F8D749A9C64E3', 1, '2026-12-18', '2026-12-19', false, NULL, 'Activated by SANA (00:FF:DD:80:82:5F)', '2026-12-18 16:26:29.789457+05:30', '2026-12-18 16:26:29.789457+05:30');


--
-- Name: licenses_id_seq; Type: SEQUENCE SET; Schema: LMS_schema; Owner: -
--

SELECT pg_catalog.setval('"LMS_schema".licenses_id_seq', 32, true);


--
-- Name: licenses licenses_pkey; Type: CONSTRAINT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".licenses
    ADD CONSTRAINT licenses_pkey PRIMARY KEY (id);


--
-- Name: licenses licenses_company_id_fkey; Type: FK CONSTRAINT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".licenses
    ADD CONSTRAINT licenses_company_id_fkey FOREIGN KEY (company_id) REFERENCES "LMS_schema".companies(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict mff07pzImOt7XfmRban3cCcHDMO8BVoVcpqfJFjXyAcYidYlgxtLOGkE8AVYmiB

