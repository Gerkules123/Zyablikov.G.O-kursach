import React from "react";
import { useHistory } from "react-router-dom";
import { createAdoptionRequest } from "../../utils/api";
import { ButtonForm } from "../ui/button-form/button-form";
import { Input } from "../ui/input/input";
import { Modal } from "../ui/modal/modal";
import styles from "./adoption-form.module.css";

export const AdoptionForm = ({ cat, onClose, extraClass = "" }) => {
  const [message, setMessage] = React.useState("");
  const [isLoading, setIsLoading] = React.useState(false);
  const [error, setError] = React.useState("");
  const history = useHistory();

  const handleSubmit = () => {
    setIsLoading(true);
    setError("");
    
    createAdoptionRequest(cat.id, message)
      .then((res) => {
        setIsLoading(false);
        onClose();
        history.push("/adoption-requests");
      })
      .catch((err) => {
        setIsLoading(false);
        setError(err.error || "Ошибка при создании заявки");
      });
  };

  return (
    <Modal onClose={onClose}>
      <div className={`${styles.form} ${extraClass}`}>
        <h3 className={`text text_type_h3 text_color_primary mb-10`}>
          Заявка на усыновление
        </h3>
        <p className={`text text_type_medium-16 text_color_secondary mb-5`}>
          Кот: <span className={styles.cat_name}>{cat.name}</span>
        </p>
        <textarea
          className={styles.textarea}
          placeholder="Расскажите, почему вы хотите усыновить этого кота..."
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          rows="5"
        />
        {error && (
          <p className={`text text_type_small text_color_error mt-5`}>
            {error}
          </p>
        )}
        <div className={styles.buttons}>
          <ButtonForm
            text={isLoading ? "Отправка..." : "Отправить заявку"}
            onClick={handleSubmit}
            disabled={isLoading}
          />
          <button
            className={`text text_type_medium-16 text_color_secondary ${styles.cancel_btn}`}
            onClick={onClose}
          >
            Отмена
          </button>
        </div>
      </div>
    </Modal>
  );
};