--
-- PostgreSQL database dump
--

\restrict 6OdyGkxxq5cqbKbB4ItNuysiZMNCEWoG7E1ogytPzWYGbXRaVFx8PIaJSELRNbr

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

ALTER TABLE IF EXISTS ONLY public.license_activations DROP CONSTRAINT IF EXISTS license_activations_license_id_fkey;
ALTER TABLE IF EXISTS ONLY public.license_activations DROP CONSTRAINT IF EXISTS license_activations_company_id_fkey;
DROP INDEX IF EXISTS public.ix_license_activations_license_id;
DROP INDEX IF EXISTS public.ix_license_activations_id;
DROP INDEX IF EXISTS public.ix_license_activations_company_id;
ALTER TABLE IF EXISTS ONLY public.license_activations DROP CONSTRAINT IF EXISTS license_activations_pkey;
ALTER TABLE IF EXISTS public.license_activations ALTER COLUMN id DROP DEFAULT;
DROP SEQUENCE IF EXISTS public.license_activations_id_seq;
DROP TABLE IF EXISTS public.license_activations;
SET default_tablespace = '';

SET default_table_access_method = heap;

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
-- Name: license_activations id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.license_activations ALTER COLUMN id SET DEFAULT nextval('public.license_activations_id_seq'::regclass);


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
-- Name: license_activations_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.license_activations_id_seq', 15, true);


--
-- Name: license_activations license_activations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.license_activations
    ADD CONSTRAINT license_activations_pkey PRIMARY KEY (id);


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
-- PostgreSQL database dump complete
--

\unrestrict 6OdyGkxxq5cqbKbB4ItNuysiZMNCEWoG7E1ogytPzWYGbXRaVFx8PIaJSELRNbr

