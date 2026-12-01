CREATE TABLE `materials` (
	`id` text PRIMARY KEY NOT NULL,
	`owner` text NOT NULL,
	`title` text NOT NULL,
	`grade` integer NOT NULL,
	`unit` text DEFAULT '' NOT NULL,
	`lesson` text DEFAULT '' NOT NULL,
	`filename` text NOT NULL,
	`size` integer NOT NULL,
	`file_key` text NOT NULL,
	`created_at` text NOT NULL
);
