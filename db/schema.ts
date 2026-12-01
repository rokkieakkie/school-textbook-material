import { sqliteTable, text, integer, primaryKey } from 'drizzle-orm/sqlite-core';
export const materials = sqliteTable('materials', {
 id: text('id').primaryKey(), owner: text('owner').notNull(), title: text('title').notNull(),
 grade: integer('grade').notNull(), unit: text('unit').notNull().default(''), lesson: text('lesson').notNull().default(''),
 filename: text('filename').notNull(), size: integer('size').notNull(), fileKey: text('file_key').notNull(), createdAt: text('created_at').notNull(),
});
export const readingNotes = sqliteTable('reading_notes', {
 owner: text('owner').notNull(),
 materialId: text('material_id').notNull(),
 notesJson: text('notes_json').notNull(),
 revision: integer('revision').notNull().default(1),
 updatedAt: text('updated_at').notNull(),
}, table => [primaryKey({columns:[table.owner,table.materialId]})]);
export const worksheetViews = sqliteTable('worksheet_views', {
 owner: text('owner').primaryKey(),
 path: text('path'),
 updatedAt: integer('updated_at').notNull(),
});
