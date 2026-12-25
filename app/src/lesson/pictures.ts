import type { Question, QuestionImage } from "../content/manifest";

/**
 * Pictures shown with a question before it is answered: only the prompt's own picture, which never shows the
 * answer. During a step-back the hint is that same picture (every level-1 question has one; the content tests
 * enforce it). The worked solution picture appears only after answering, in the feedback.
 */
export function questionPictures(question: Question): QuestionImage[] {
  return question.prompt.images;
}
