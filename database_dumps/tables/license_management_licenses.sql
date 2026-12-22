--
-- PostgreSQL database dump
--

\restrict RwY7Ak0AUhzDV6BjZ67S4COQhxuB0Cwr3dkLWn8g8lZaP43ivSxFIeotRl2G9LJ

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

ALTER TABLE IF EXISTS ONLY public.licenses DROP CONSTRAINT IF EXISTS licenses_company_id_fkey;
DROP INDEX IF EXISTS public.ix_licenses_license_key;
DROP INDEX IF EXISTS public.ix_licenses_id;
DROP INDEX IF EXISTS public.ix_licenses_company_id;
ALTER TABLE IF EXISTS ONLY public.licenses DROP CONSTRAINT IF EXISTS licenses_pkey;
ALTER TABLE IF EXISTS public.licenses ALTER COLUMN id DROP DEFAULT;
DROP SEQUENCE IF EXISTS public.licenses_id_seq;
DROP TABLE IF EXISTS public.licenses;
SET default_tablespace = '';

SET default_table_access_method = heap;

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
-- Name: licenses id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.licenses ALTER COLUMN id SET DEFAULT nextval('public.licenses_id_seq'::regclass);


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
-- Name: licenses_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.licenses_id_seq', 37, true);


--
-- Name: licenses licenses_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.licenses
    ADD CONSTRAINT licenses_pkey PRIMARY KEY (id);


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
-- Name: licenses licenses_company_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.licenses
    ADD CONSTRAINT licenses_company_id_fkey FOREIGN KEY (company_id) REFERENCES public.companies(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict RwY7Ak0AUhzDV6BjZ67S4COQhxuB0Cwr3dkLWn8g8lZaP43ivSxFIeotRl2G9LJ

