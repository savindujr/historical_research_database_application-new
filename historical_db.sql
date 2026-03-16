-- Drop and recreate database
DROP DATABASE IF EXISTS Historical_DB;
CREATE DATABASE Historical_DB;
USE Historical_DB;

-- =====================================================
-- 1. REFERENCE TABLES (For Dropdown Values)
-- =====================================================

CREATE TABLE Priority (
    priority_id INT PRIMARY KEY AUTO_INCREMENT,
    priority_name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE Status (
    status_id INT PRIMARY KEY AUTO_INCREMENT,
    status_name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE Description (
    description_id INT PRIMARY KEY AUTO_INCREMENT,
    description_name VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE ArchiveLocation (
    location_id INT PRIMARY KEY AUTO_INCREMENT,
    location_name VARCHAR(255) NOT NULL UNIQUE
);

-- =====================================================
-- 2. SINGLE USER TABLE (using email as username)
-- =====================================================

CREATE TABLE IF NOT EXISTS users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(255) NOT NULL UNIQUE,  -- email is now the username
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL,
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 3. MAIN RESEARCH ITEMS TABLE
-- =====================================================

CREATE TABLE ResearchItems (
    ID INT PRIMARY KEY AUTO_INCREMENT,
    Start_Date DATE,
    End_Date DATE,
    Name_of_Researcher VARCHAR(255),
    Name_of_Reviewer VARCHAR(255),
    Description_ID INT,
    Priority_ID INT,
    Status_ID INT,
    Archive_Location_ID INT,
    Other_Links TEXT,
    ID_Notes TEXT,
    created_by INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- Foreign Keys
    FOREIGN KEY (Description_ID) REFERENCES Description(description_id) ON DELETE SET NULL,
    FOREIGN KEY (Priority_ID) REFERENCES Priority(priority_id) ON DELETE SET NULL,
    FOREIGN KEY (Status_ID) REFERENCES Status(status_id) ON DELETE SET NULL,
    FOREIGN KEY (Archive_Location_ID) REFERENCES ArchiveLocation(location_id) ON DELETE SET NULL,
    FOREIGN KEY (created_by) REFERENCES users(user_id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 4. ARCHIVE REFERENCES TABLE
-- =====================================================

CREATE TABLE ArchiveReferences (
    reference_id INT PRIMARY KEY AUTO_INCREMENT,
    research_item_id INT NOT NULL,
    reference_code VARCHAR(255) NOT NULL,
    reference_url VARCHAR(500),
    description TEXT,
    created_by INT,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- Foreign Keys with CASCADE DELETE
    FOREIGN KEY (research_item_id) REFERENCES ResearchItems(ID) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(user_id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 5. DOCUMENTS TABLE
-- =====================================================

CREATE TABLE Documents (
    document_id INT PRIMARY KEY AUTO_INCREMENT,
    research_item_id INT NOT NULL,
    document_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size BIGINT,
    file_type VARCHAR(100),
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    description TEXT,
    created_by INT,
    -- Foreign Keys with CASCADE DELETE
    FOREIGN KEY (research_item_id) REFERENCES ResearchItems(ID) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(user_id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 6. INSERT YOUR REFERENCE DATA
-- =====================================================

-- Priority levels
INSERT INTO Priority (priority_name) VALUES
('High'),
('Medium'),
('Low'),
('Critical'),
('Routine');

-- Status options
INSERT INTO Status (status_name) VALUES
('Pending'),
('In progress'),
('Completed'),
('On Hold'),
('Archived'),
('Under Review'),
('Requires Revision');

-- Description types (Māori/New Zealand context)
INSERT INTO Description (description_name) VALUES
('Te Kara'),
('He Wakaputanga'),
('Law of Nations'),
('Te Tiriti o Waitangi'),
('Whakapapa Research'),
('Oral History'),
('Land Records'),
('Cultural Heritage'),
('Language Revitalization'),
('Traditional Knowledge');

-- Archive locations
INSERT INTO ArchiveLocation (location_name) VALUES
('NZ Turnbull Library'),
('NZ Archives'),
('UK Archives'),
('USA Archives'),
('Private Collection'),
('Website/Digital'),
('National Library of NZ'),
('Alexander Turnbull Library'),
('Archives NZ - Wellington'),
('Auckland Museum'),
('Te Papa Tongarewa'),
('Hocken Collections'),
('Local Marae Archive'),
('Iwi Repository');

-- =====================================================
-- 7. CREATE Default Users
-- =====================================================

INSERT INTO users (email, password_hash, first_name, last_name) 
VALUES (
    'admin@tiakitaongatrust', 
    SHA2('admin@123', 256), 
    'System', 
    'Administrator'
);

-- Create Chairperson (Rachel)
INSERT INTO users (email, password_hash, first_name, last_name) 
VALUES (
    'rachel.witana@tiakitaongatrust.co.nz', 
    SHA2('ttt262', 256), 
    'Rachel', 
    'Witana'
);

-- =====================================================
-- 8. INSERT YOUR SAMPLE RESEARCH ITEMS
-- =====================================================

-- Insert sample research items (all created by admin user_id=1)
INSERT INTO ResearchItems (Start_Date, End_Date, Name_of_Researcher, Name_of_Reviewer,
    Description_ID, Priority_ID, Status_ID, Archive_Location_ID, Other_Links, ID_Notes, created_by)
VALUES (
    '2023-10-01', '2024-03-15', 'A. Researcher', 'Dr. Smith',
    (SELECT description_id FROM Description WHERE description_name = 'Te Kara'),
    (SELECT priority_id FROM Priority WHERE priority_name = 'High'),
    (SELECT status_id FROM Status WHERE status_name = 'Completed'),
    (SELECT location_id FROM ArchiveLocation WHERE location_name = 'NZ Archives'),
    'https://natlib.govt.nz/te-kara,https://teara.govt.nz/en/maori-flags',
    'Research into the history and significance of Te Kara.',
    1
);

INSERT INTO ResearchItems (Start_Date, End_Date, Name_of_Researcher, Name_of_Reviewer,
    Description_ID, Priority_ID, Status_ID, Archive_Location_ID, Other_Links, ID_Notes, created_by)
VALUES (
    '2024-01-15', NULL, 'T. Kāretu', 'Prof. Williams',
    (SELECT description_id FROM Description WHERE description_name = 'He Wakaputanga'),
    (SELECT priority_id FROM Priority WHERE priority_name = 'Critical'),
    (SELECT status_id FROM Status WHERE status_name = 'In progress'),
    (SELECT location_id FROM ArchiveLocation WHERE location_name = 'NZ Turnbull Library'),
    'https://archives.govt.nz/he-wakaputanga,https://nzhistory.govt.nz/politics/declaration-of-independence',
    'Ongoing research into He Wakaputanga o te Rangatiratanga o Nu Tireni (1835).',
    1
);

INSERT INTO ResearchItems (Start_Date, End_Date, Name_of_Researcher, Name_of_Reviewer,
    Description_ID, Priority_ID, Status_ID, Archive_Location_ID, Other_Links, ID_Notes, created_by)
VALUES (
    '2023-11-20', '2024-02-28', 'M. Jones', 'Dr. Chris',
    (SELECT description_id FROM Description WHERE description_name = 'Law of Nations'),
    (SELECT priority_id FROM Priority WHERE priority_name = 'Medium'),
    (SELECT status_id FROM Status WHERE status_name = 'Under Review'),
    (SELECT location_id FROM ArchiveLocation WHERE location_name = 'UK Archives'),
    'https://treaties.un.org,https://legal.un.org/ilc',
    'Research into how 19th century international law was applied in NZ context.',
    1
);

-- =====================================================
-- 9. INSERT YOUR SAMPLE ARCHIVE REFERENCES
-- =====================================================

-- For item 1 (Te Kara)
INSERT INTO ArchiveReferences (research_item_id, reference_code, reference_url, description, created_by) VALUES
(1, 'TK-001/2024', NULL, 'Main archive reference for Te Kara documents', 1),
(1, 'TK-002/2024', NULL, 'Supplementary materials and correspondence', 1),
(1, 'https://archives.govt.nz/te-kara-collection', 'https://archives.govt.nz/te-kara-collection', 'Online collection link', 1);

-- For item 2 (He Wakaputanga)
INSERT INTO ArchiveReferences (research_item_id, reference_code, reference_url, description, created_by) VALUES
(2, 'HW-042/2024', NULL, 'Original declaration documents', 1),
(2, 'HW-043/2024', NULL, 'Related correspondence and notes', 1),
(2, 'NZ History Online', 'https://nzhistory.govt.nz/politics/declaration-of-independence', 'Online reference', 1);

-- For item 3 (Law of Nations)
INSERT INTO ArchiveReferences (research_item_id, reference_code, reference_url, description, created_by) VALUES
(3, 'LON-015/2023', NULL, 'Primary legal documents', 1),
(3, 'LON-016/2023', NULL, 'Commentary and analysis', 1);

-- =====================================================
-- 10. INSERT YOUR SAMPLE DOCUMENTS
-- =====================================================

INSERT INTO Documents (research_item_id, document_name, file_path, file_type, description, created_by, file_size) VALUES
(1, 'Te Kara Historical Analysis.pdf', '/uploads/te_kara_historical_analysis.pdf', 'application/pdf', 'Complete research report', 1, 2048576),
(1, '19th Century Flag Sketches.zip', '/uploads/flag_sketches_archive.zip', 'application/zip', 'Archival sketches', 1, 5242880),
(1, 'Oral History Transcripts - Kaumātua Interviews.docx', '/uploads/te_kara_oral_history.docx', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'Interview transcripts', 1, 1048576);

INSERT INTO Documents (research_item_id, document_name, file_path, file_type, description, created_by, file_size) VALUES
(2, 'He Wakaputanga Original Document Scan.pdf', '/uploads/he_wakaputanga_original_scan.pdf', 'application/pdf', 'High-resolution scan of 1835 declaration', 1, 10485760),
(2, 'Signature Analysis Report.pdf', '/uploads/signature_analysis_report.pdf', 'application/pdf', 'Forensic analysis of signatures', 1, 3072000);

INSERT INTO Documents (research_item_id, document_name, file_path, file_type, description, created_by, file_size) VALUES
(3, 'International Law Analysis - Wai 262.pdf', '/uploads/international_law_analysis.pdf', 'application/pdf', 'Analysis of international law implications', 1, 4194304);

-- =====================================================
-- 11. FINAL CHECK
-- =====================================================

-- Simple queries for your frontend:

-- Get all research items for index page
SELECT 
    ri.ID,
    ri.Start_Date,
    ri.End_Date,
    ri.Name_of_Researcher,
    d.description_name as Description,
    p.priority_name as Priority,
    s.status_name as Status,
    al.location_name as ArchiveLocation,
    (SELECT COUNT(*) FROM ArchiveReferences WHERE research_item_id = ri.ID) as ArchiveRefCount,
    (SELECT COUNT(*) FROM Documents WHERE research_item_id = ri.ID) as DocumentCount
FROM ResearchItems ri
LEFT JOIN Description d ON ri.Description_ID = d.description_id
LEFT JOIN Priority p ON ri.Priority_ID = p.priority_id
LEFT JOIN Status s ON ri.Status_ID = s.status_id
LEFT JOIN ArchiveLocation al ON ri.Archive_Location_ID = al.location_id
ORDER BY ri.ID DESC;

-- Get single research item for view page
SELECT 
    ri.*,
    d.description_name as Description,
    p.priority_name as Priority,
    s.status_name as Status,
    al.location_name as ArchiveLocation,
    u.email as created_by_email,
    CONCAT(u.first_name, ' ', u.last_name) as created_by_name
FROM ResearchItems ri
LEFT JOIN Description d ON ri.Description_ID = d.description_id
LEFT JOIN Priority p ON ri.Priority_ID = p.priority_id
LEFT JOIN Status s ON ri.Status_ID = s.status_id
LEFT JOIN ArchiveLocation al ON ri.Archive_Location_ID = al.location_id
LEFT JOIN users u ON ri.created_by = u.user_id
WHERE ri.ID = 1;

-- Get archive references for an item
SELECT ar.*, u.email as created_by_email
FROM ArchiveReferences ar
LEFT JOIN users u ON ar.created_by = u.user_id
WHERE ar.research_item_id = 1 
ORDER BY ar.created_date DESC;

-- Get documents for an item
SELECT d.*, u.email as uploaded_by_email
FROM Documents d
LEFT JOIN users u ON d.created_by = u.user_id
WHERE d.research_item_id = 1 
ORDER BY d.upload_date DESC;

-- Get dropdown values for forms
SELECT priority_id, priority_name FROM Priority ORDER BY priority_name;
SELECT status_id, status_name FROM Status ORDER BY status_name;
SELECT description_id, description_name FROM Description ORDER BY description_name;
SELECT location_id, location_name FROM ArchiveLocation ORDER BY location_name;

-- Simple login query (using email only)
SELECT * FROM users WHERE email = 'admin@historicaldb.com' AND password_hash = SHA2('admin@123', 256);

-- Show all tables
SHOW TABLES;
SELECT * FROM users;