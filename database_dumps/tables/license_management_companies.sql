--
-- PostgreSQL database dump
--

\restrict dpcmudtPXrGJeEUZDyoLbzdb3D1NR5dI8sfoBZTv4h80ZHgOV0rYTMq7vu8z4rF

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

DROP INDEX IF EXISTS public.ix_companies_id;
DROP INDEX IF EXISTS public.ix_companies_company_id;
ALTER TABLE IF EXISTS ONLY public.companies DROP CONSTRAINT IF EXISTS companies_pkey;
ALTER TABLE IF EXISTS public.companies ALTER COLUMN id DROP DEFAULT;
DROP SEQUENCE IF EXISTS public.companies_id_seq;
DROP TABLE IF EXISTS public.companies;
SET default_tablespace = '';

SET default_table_access_method = heap;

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
-- Name: companies id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.companies ALTER COLUMN id SET DEFAULT nextval('public.companies_id_seq'::regclass);


--
-- Data for Name: companies; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.companies (id, company_id, company_name, supervisor_name, supervisor_email, supervisor_phone, logo_path, created_at, updated_at) VALUES (1, 'COMP-CMTI', 'CMTI', 'CMTI Admin', 'radhachandu2001@gmail.com', '+917259250838', NULL, '2026-10-28 16:24:14.914594+05:30', '2026-12-02 17:14:01.672275+05:30');


--
-- Name: companies_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.companies_id_seq', 1, true);


--
-- Name: companies companies_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.companies
    ADD CONSTRAINT companies_pkey PRIMARY KEY (id);


--
-- Name: ix_companies_company_id; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_companies_company_id ON public.companies USING btree (company_id);


--
-- Name: ix_companies_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_companies_id ON public.companies USING btree (id);


--
-- PostgreSQL database dump complete
--

\unrestrict dpcmudtPXrGJeEUZDyoLbzdb3D1NR5dI8sfoBZTv4h80ZHgOV0rYTMq7vu8z4rF

