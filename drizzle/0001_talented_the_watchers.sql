CREATE TABLE `reading_notes` (
	`owner` text NOT NULL,
	`material_id` text NOT NULL,
	`notes_json` text NOT NULL,
	`revision` integer DEFAULT 1 NOT NULL,
	`updated_at` text NOT NULL,
	PRIMARY KEY(`owner`, `material_id`)
);
