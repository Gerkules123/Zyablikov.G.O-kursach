import React from "react";
import { UserContext } from "../../utils/context";
import styles from "./adoption-request-card.module.css";

export const AdoptionRequestCard = ({ 
  request, 
  onApprove, 
  onReject, 
  extraClass = "" 
}) => {
  const [user] = React.useContext(UserContext);
  const isOwner = request.cat_owner_id === user.id;
  const isAdmin = user.is_staff || user.is_superuser;
  
  const getStatusText = (status) => {
    switch(status) {
      case 'pending': return 'На рассмотрении';
      case 'approved': return 'Одобрена';
      case 'rejected': return 'Отклонена';
      default: return status;
    }
  };
  
  const getStatusColor = (status) => {
    switch(status) {
      case 'pending': return styles.status_pending;
      case 'approved': return styles.status_approved;
      case 'rejected': return styles.status_rejected;
      default: return '';
    }
  };

  return (
    <article className={`${styles.card} ${extraClass}`}>
      <div className={styles.header}>
        <div>
          <p className={`text text_type_h3 text_color_primary`}>
            {request.cat_name}
          </p>
          <p className={`text text_type_small text_color_secondary mt-5`}>
            Заявитель: {request.applicant_name}
          </p>
        </div>
        <span className={`${styles.status} ${getStatusColor(request.status)}`}>
          {getStatusText(request.status)}
        </span>
      </div>
      
      {request.message && (
        <div className={styles.message}>
          <p className={`text text_type_small text_color_secondary`}>
            Сообщение:
          </p>
          <p className={`text text_type_medium-14 text_color_primary mt-5`}>
            {request.message}
          </p>
        </div>
      )}
      
      {request.admin_comment && (
        <div className={styles.admin_comment}>
          <p className={`text text_type_small text_color_secondary`}>
            Комментарий администратора:
          </p>
          <p className={`text text_type_medium-14 text_color_primary mt-5`}>
            {request.admin_comment}
          </p>
        </div>
      )}
      
      <div className={styles.footer}>
        <p className={`text text_type_small text_color_secondary`}>
          Создана: {new Date(request.created_at).toLocaleDateString()}
        </p>
        
        {isOwner && request.status === 'pending' && (
          <div className={styles.admin_buttons}>
            <button className={styles.approve_btn} onClick={() => onApprove(request.id)}>
              Одобрить
            </button>
            <button className={styles.reject_btn} onClick={() => onReject(request.id)}>
              Отклонить
            </button>
          </div>
        )}
      </div>
    </article>
  );
};