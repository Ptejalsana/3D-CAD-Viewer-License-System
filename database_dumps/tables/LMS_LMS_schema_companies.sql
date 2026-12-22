--
-- PostgreSQL database dump
--

\restrict WxrWKAnzJho0pi2qDBVpa7bQdLdegvLD27FOFNHxoIK5oVXkcgGBmZNfbgir9ar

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

ALTER TABLE IF EXISTS ONLY "LMS_schema".companies DROP CONSTRAINT IF EXISTS companies_pkey;
ALTER TABLE IF EXISTS ONLY "LMS_schema".companies DROP CONSTRAINT IF EXISTS companies_company_id_key;
ALTER TABLE IF EXISTS "LMS_schema".companies ALTER COLUMN id DROP DEFAULT;
DROP SEQUENCE IF EXISTS "LMS_schema".companies_id_seq;
DROP TABLE IF EXISTS "LMS_schema".companies;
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
-- Name: companies id; Type: DEFAULT; Schema: LMS_schema; Owner: -
--

ALTER TABLE ONLY "LMS_schema".companies ALTER COLUMN id SET DEFAULT nextval('"LMS_schema".companies_id_seq'::regclass);


--
-- Data for Name: companies; Type: TABLE DATA; Schema: LMS_schema; Owner: -
--

INSERT INTO "LMS_schema".companies (id, company_id, company_name, supervisor_name, supervisor_email, supervisor_phone, logo_path, created_at, updated_at) VALUES (1, 'COMP-CMTITEAM', 'CMTI Team', 'CMTI Team Admin', 'radhachandu2001@gmail.com', '+917259250838', NULL, '2026-12-03 09:37:59.009479+05:30', '2026-12-03 09:40:24.989279+05:30');
INSERT INTO "LMS_schema".companies (id, company_id, company_name, supervisor_name, supervisor_email, supervisor_phone, logo_path, created_at, updated_at) VALUES (2, 'COMP-CMTI', 'CMTI', 'CMTI Admin', 'radhachandu2001@gmail.com', '+917259250838', NULL, '2026-12-03 09:38:00.802034+05:30', '2026-12-18 16:26:29.789457+05:30');


--
-- Name: companies_id_seq; Type: SEQUENCE SET; Schema: LMS_schema; Owner: -
--

SELECT pg_catalog.setval('"LMS_schema".companies_id_seq', 2, true);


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
-- PostgreSQL database dump complete
--

\unrestrict WxrWKAnzJho0pi2qDBVpa7bQdLdegvLD27FOFNHxoIK5oVXkcgGBmZNfbgir9ar

