CREATE DATABASE seo_audit_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'seo_user'@'localhost' IDENTIFIED BY 'strong_password';
GRANT ALL PRIVILEGES ON seo_audit_db.* TO 'seo_user'@'localhost';
FLUSH PRIVILEGES;
